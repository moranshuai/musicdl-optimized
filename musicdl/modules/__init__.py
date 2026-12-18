'''initialize'''
from . import utils as _utils
from .sources import MusicClientBuilder, BaseMusicClient, BuildMusicClient
from .utils import (
    # core classes
    BaseModuleBuilder, LoggerHandle, AudioLinkTester, WhisperLRC, SongInfo, SongInfoUtils, LyricSearchClient, IOUtils,
    # functions
    cachecookies, resp2json, isvalidresp, safeextractfromdict, printfullline, usesearchheaderscookies, printtable, usedownloadheaderscookies, useparseheaderscookies, legalizestring, optionalimport, cookies2dict, cookies2string, 
    extractdurationsecondsfromlrc, optionalimportfrom, searchdictbykey, cursorpickintable, obtainhostname, hostmatchessuffix, smarttrunctable, colorize, dedupkeeporder, hashablesth, safefunctioncall,
    # lambda functions
    cleanlrc,
)


def __getattr__(name: str):
    if hasattr(_utils, name):
        obj = getattr(_utils, name)
        globals()[name] = obj
        return obj
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")