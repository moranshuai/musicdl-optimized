'''
Function:
    Implementation of ThirdPartyParserRouter (circuit breaker + latency ranking + batched racing)
Author:
    Zhenchao Jin (optimized)
'''
from __future__ import annotations
import time
import atexit
import threading
from dataclasses import dataclass
from typing import Callable, Optional, Sequence
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from .data import SongInfo
from .misc import AudioLinkTester


@dataclass
class _ParserHealth:
    fail_streak: int = 0
    cooldown_until: float = 0.0
    ema_latency: float = 2.0
    success_count: int = 0


class ThirdPartyParserRouter:
    '''Shared circuit breaker and batched-racing router for third-party music parsers.'''
    _health: dict[tuple[str, str], _ParserHealth] = {}
    _lock = threading.Lock()
    _executor: Optional[ThreadPoolExecutor] = None
    _executor_lock = threading.Lock()

    @classmethod
    def _get_executor(cls) -> ThreadPoolExecutor:
        if cls._executor is None:
            with cls._executor_lock:
                if cls._executor is None:
                    cls._executor = ThreadPoolExecutor(max_workers=24, thread_name_prefix="musicdl-parser")
                    atexit.register(cls._executor.shutdown, False)
        return cls._executor

    @classmethod
    def reset(cls, namespace: Optional[str] = None) -> None:
        with cls._lock:
            if namespace is None:
                cls._health.clear()
            else:
                for k in [k for k in cls._health if k[0] == namespace]:
                    del cls._health[k]

    @classmethod
    def _record_success(cls, key: tuple[str, str], elapsed: float) -> None:
        with cls._lock:
            st = cls._health.setdefault(key, _ParserHealth())
            st.fail_streak = 0
            st.cooldown_until = 0.0
            st.ema_latency = elapsed if st.success_count == 0 else (0.7 * st.ema_latency + 0.3 * elapsed)
            st.success_count += 1

    @classmethod
    def _record_failure(cls, key: tuple[str, str], is_exception: bool, cooldown_s: float = 180.0) -> None:
        with cls._lock:
            st = cls._health.setdefault(key, _ParserHealth())
            st.fail_streak += 1
            # Trip circuit immediately on network/HTTP exceptions; allow 3 consecutive empty misses for working endpoints
            threshold = 1 if is_exception else 3
            if st.fail_streak >= threshold:
                st.cooldown_until = time.monotonic() + cooldown_s

    @classmethod
    def _rank_candidates(cls, namespace: str, funcs: Sequence[Callable], allow_half_open: bool = False) -> list[Callable]:
        now = time.monotonic()
        healthy: list[tuple[tuple, Callable]] = []
        cooled: list[tuple[float, int, Callable]] = []
        with cls._lock:
            for idx, fn in enumerate(funcs):
                key = (namespace, getattr(fn, "__name__", repr(fn)))
                st = cls._health.get(key)
                if st is None:
                    healthy.append(((1, 2.0, idx), fn))
                elif now < st.cooldown_until:
                    cooled.append((st.cooldown_until, idx, fn))
                else:
                    # Proven-working fast parsers come first, ordered by EMA latency
                    rank = (0 if st.success_count > 0 else 1, st.ema_latency, idx)
                    healthy.append((rank, fn))
        healthy.sort(key=lambda item: item[0])
        ordered = [fn for _, fn in healthy]
        if not ordered and allow_half_open and cooled:
            cooled.sort(key=lambda item: (item[0], item[1]))
            ordered = [fn for _, _, fn in cooled[:2]]
        return ordered

    @classmethod
    def parse(
        cls,
        namespace: str,
        tiers: Sequence[Sequence[Callable]],
        search_result: dict,
        request_overrides: Optional[dict],
        default_song_info_factory: Callable[[], SongInfo],
        *,
        batch_size: int = 3,
        preferred_exts: set[str] | tuple[str, ...] = ("flac", "wav", "alac", "ape"),
        batch_timeout: float = 8.0,
        lossless_grace_s: float = 0.4,
        cooldown_s: float = 180.0,
    ) -> SongInfo:
        executor = cls._get_executor()
        best_song: Optional[SongInfo] = None
        preferred_set = set(preferred_exts)

        def _invoke(fn: Callable) -> Optional[SongInfo]:
            key = (namespace, getattr(fn, "__name__", repr(fn)))
            t0 = time.monotonic()
            try:
                res = fn(dict(search_result), dict(request_overrides or {}))
                elapsed = time.monotonic() - t0
                if isinstance(res, SongInfo) and res.with_valid_download_url and res.ext in AudioLinkTester.VALID_AUDIO_EXTS:
                    cls._record_success(key, elapsed)
                    return res
                cls._record_failure(key, is_exception=False, cooldown_s=cooldown_s)
                return None
            except Exception:
                cls._record_failure(key, is_exception=True, cooldown_s=cooldown_s)
                return None

        any_ran = False
        for tier in tiers:
            ranked = cls._rank_candidates(namespace, tier, allow_half_open=False)
            if not ranked:
                continue
            any_ran = True
            for start in range(0, len(ranked), max(1, batch_size)):
                batch = ranked[start: start + max(1, batch_size)]
                pending = {executor.submit(_invoke, fn) for fn in batch}
                deadline = time.monotonic() + batch_timeout
                got_valid_at: Optional[float] = None
                while pending:
                    now = time.monotonic()
                    remaining = deadline - now
                    if got_valid_at is not None:
                        remaining = min(remaining, (got_valid_at + lossless_grace_s) - now)
                    if remaining <= 0:
                        break
                    done, pending = wait(pending, timeout=remaining, return_when=FIRST_COMPLETED)
                    if not done:
                        break
                    for fut in done:
                        try:
                            cand = fut.result()
                        except Exception:
                            cand = None
                        if cand is None:
                            continue
                        if best_song is None or (cand.ext in preferred_set and best_song.ext not in preferred_set) or cand.largerthan(best_song):
                            best_song = cand
                        if best_song.ext in preferred_set:
                            # Cancel any unstarted futures in this batch and return immediately without blocking on stragglers
                            for p in pending:
                                p.cancel()
                            return best_song
                        if got_valid_at is None:
                            got_valid_at = time.monotonic()
                for p in pending:
                    p.cancel()
                if best_song is not None and best_song.with_valid_download_url:
                    return best_song

        # Half-open fallback if every parser across all tiers was cooled down
        if not any_ran:
            all_funcs = [fn for tier in tiers for fn in tier]
            for fn in cls._rank_candidates(namespace, all_funcs, allow_half_open=True):
                cand = _invoke(fn)
                if cand is not None:
                    return cand

        return best_song if best_song is not None else default_song_info_factory()
