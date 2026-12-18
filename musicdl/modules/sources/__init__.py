'''initialize'''
import importlib
from ..utils import BaseModuleBuilder
from .base import BaseMusicClient, BaseMusicClientKwargs


_LAZY_CLIENT_SPECS = {
    # Platforms in Greater China
    'QQMusicClient': ('musicdl.modules.sources.qq', 'QQMusicClient'),
    'KugouMusicClient': ('musicdl.modules.sources.kugou', 'KugouMusicClient'),
    'StreetVoiceMusicClient': ('musicdl.modules.sources.streetvoice', 'StreetVoiceMusicClient'),
    'SodaMusicClient': ('musicdl.modules.sources.soda', 'SodaMusicClient'),
    'FiveSingMusicClient': ('musicdl.modules.sources.fivesing', 'FiveSingMusicClient'),
    'NeteaseMusicClient': ('musicdl.modules.sources.netease', 'NeteaseMusicClient'),
    'QianqianMusicClient': ('musicdl.modules.sources.qianqian', 'QianqianMusicClient'),
    'MiguMusicClient': ('musicdl.modules.sources.migu', 'MiguMusicClient'),
    'KuwoMusicClient': ('musicdl.modules.sources.kuwo', 'KuwoMusicClient'),
    'BilibiliMusicClient': ('musicdl.modules.sources.bilibili', 'BilibiliMusicClient'),
    'BodianMusicClient': ('musicdl.modules.sources.bodian', 'BodianMusicClient'),
    'MOOVMusicClient': ('musicdl.modules.sources.moov', 'MOOVMusicClient'),
    # Global Streaming / Indie
    'YouTubeMusicClient': ('musicdl.modules.sources.youtube', 'YouTubeMusicClient'),
    'JooxMusicClient': ('musicdl.modules.sources.joox', 'JooxMusicClient'),
    'AppleMusicClient': ('musicdl.modules.sources.apple', 'AppleMusicClient'),
    'JamendoMusicClient': ('musicdl.modules.sources.jamendo', 'JamendoMusicClient'),
    'SoundCloudMusicClient': ('musicdl.modules.sources.soundcloud', 'SoundCloudMusicClient'),
    'DeezerMusicClient': ('musicdl.modules.sources.deezer', 'DeezerMusicClient'),
    'QobuzMusicClient': ('musicdl.modules.sources.qobuz', 'QobuzMusicClient'),
    'SpotifyMusicClient': ('musicdl.modules.sources.spotify', 'SpotifyMusicClient'),
    'TIDALMusicClient': ('musicdl.modules.sources.tidal', 'TIDALMusicClient'),
    'FMAMusicClient': ('musicdl.modules.sources.fma', 'FMAMusicClient'),
    'JioSaavnMusicClient': ('musicdl.modules.sources.jiosaavn', 'JioSaavnMusicClient'),
    'OpenGameArtMusicClient': ('musicdl.modules.sources.opengameart', 'OpenGameArtMusicClient'),
    'SunoMusicClient': ('musicdl.modules.sources.suno', 'SunoMusicClient'),
    'WikimediaCommonsMusicClient': ('musicdl.modules.sources.wikimediacommons', 'WikimediaCommonsMusicClient'),
    'AudiusMusicClient': ('musicdl.modules.sources.audius', 'AudiusMusicClient'),
    'CCMixterMusicClient': ('musicdl.modules.sources.ccmixter', 'CCMixterMusicClient'),
    # Audio / Radio
    'XimalayaMusicClient': ('musicdl.modules.audiobooks.ximalaya', 'XimalayaMusicClient'),
    'LizhiMusicClient': ('musicdl.modules.audiobooks.lizhi', 'LizhiMusicClient'),
    'QingtingMusicClient': ('musicdl.modules.audiobooks.qingting', 'QingtingMusicClient'),
    'LRTSMusicClient': ('musicdl.modules.audiobooks.lrts', 'LRTSMusicClient'),
    'ITunesMusicClient': ('musicdl.modules.audiobooks.itunes', 'ITunesMusicClient'),
    # Aggregators / Multi-Source Gateways
    'MP3JuiceMusicClient': ('musicdl.modules.common.mp3juice', 'MP3JuiceMusicClient'),
    'TuneHubMusicClient': ('musicdl.modules.common.tunehub', 'TuneHubMusicClient'),
    'GDStudioMusicClient': ('musicdl.modules.common.gdstudio', 'GDStudioMusicClient'),
    'MyFreeMP3MusicClient': ('musicdl.modules.common.myfreemp3', 'MyFreeMP3MusicClient'),
    'JBSouMusicClient': ('musicdl.modules.common.jbsou', 'JBSouMusicClient'),
    'XiaoBaiMusicClient': ('musicdl.modules.common.xiaobai', 'XiaoBaiMusicClient'),
    # Unofficial Download Sites / Scrapers
    'MituMusicClient': ('musicdl.modules.thirdpartysites.mitu', 'MituMusicClient'),
    'BuguyyMusicClient': ('musicdl.modules.thirdpartysites.buguyy', 'BuguyyMusicClient'),
    'GequbaoMusicClient': ('musicdl.modules.thirdpartysites.gequbao', 'GequbaoMusicClient'),
    'YinyuedaoMusicClient': ('musicdl.modules.thirdpartysites.yinyuedao', 'YinyuedaoMusicClient'),
    'XiagebaMusicClient': ('musicdl.modules.thirdpartysites.xiageba', 'XiagebaMusicClient'),
    'FangpiMusicClient': ('musicdl.modules.thirdpartysites.fangpi', 'FangpiMusicClient'),
    'FiveSongMusicClient': ('musicdl.modules.thirdpartysites.fivesong', 'FiveSongMusicClient'),
    'KKWSMusicClient': ('musicdl.modules.thirdpartysites.kkws', 'KKWSMusicClient'),
    'GequhaiMusicClient': ('musicdl.modules.thirdpartysites.gequhai', 'GequhaiMusicClient'),
    'HeishanMusicClient': ('musicdl.modules.thirdpartysites.heishan', 'HeishanMusicClient'),
    'HTQYYMusicClient': ('musicdl.modules.thirdpartysites.htqyy', 'HTQYYMusicClient'),
    'TwoT58MusicClient': ('musicdl.modules.thirdpartysites.twot58', 'TwoT58MusicClient'),
    'YinyuekuMusicClient': ('musicdl.modules.thirdpartysites.yinyueku', 'YinyuekuMusicClient'),
    'GequkeMusicClient': ('musicdl.modules.thirdpartysites.gequke', 'GequkeMusicClient'),
    'MGMP3MusicClient': ('musicdl.modules.thirdpartysites.mgmp3', 'MGMP3MusicClient'),
    'LeedodoMusicClient': ('musicdl.modules.thirdpartysites.leedodo', 'LeedodoMusicClient'),
    'SgogoMusicClient': ('musicdl.modules.thirdpartysites.sgogo', 'SgogoMusicClient'),
    'XMFWAVMusicClient': ('musicdl.modules.thirdpartysites.xmfwav', 'XMFWAVMusicClient'),
}


'''MusicClientBuilder'''
class MusicClientBuilder(BaseModuleBuilder):
    REGISTERED_MODULES = dict(_LAZY_CLIENT_SPECS)


'''BuildMusicClient'''
BuildMusicClient = MusicClientBuilder().build


def __getattr__(name: str):
    if name in _LAZY_CLIENT_SPECS:
        mod_path, attr_name = _LAZY_CLIENT_SPECS[name]
        cls = getattr(importlib.import_module(mod_path), attr_name)
        globals()[name] = cls
        return cls
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")