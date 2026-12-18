'''initialize'''
import importlib
from .data import SongInfo
from .songinfoutils import SongInfoUtils
from .modulebuilder import BaseModuleBuilder
from .hosts import obtainhostname, hostmatchessuffix
from .importutils import optionalimport, optionalimportfrom
from .cookies import cookies2dict, cookies2string, cachecookies
from .lyric import WhisperLRC, LyricSearchClient, extractdurationsecondsfromlrc, cleanlrc
from .logger import LoggerHandle, colorize, printtable, printfullline, smarttrunctable, cursorpickintable
from .misc import AudioLinkTester, IOUtils, legalizestring, resp2json, isvalidresp, safeextractfromdict, usedownloadheaderscookies, useparseheaderscookies, usesearchheaderscookies, searchdictbykey, dedupkeeporder, hashablesth, safefunctioncall

_LAZY_UTILS = {
    'HLSDownloader': ('.hls', 'HLSDownloader'),
    'RandomIPGenerator': ('.ip', 'RandomIPGenerator'),
    'QuarkParser': ('.quarkparser', 'QuarkParser'),
    'LanZouYParser': ('.lanzouyparser', 'LanZouYParser'),
    'ThirdPartyParserRouter': ('.parserrouter', 'ThirdPartyParserRouter'),
    'CmdArg': ('.cmd', 'CmdArg'),
    'CmdOp': ('.cmd', 'CmdOp'),
    'CommandBuilder': ('.cmd', 'CommandBuilder'),
    'CommandModsApplier': ('.cmd', 'CommandModsApplier'),
    'FFmpegCommandFactory': ('.cmd', 'FFmpegCommandFactory'),
    'FFprobeCommandFactory': ('.cmd', 'FFprobeCommandFactory'),
    'MetaflacCommandFactory': ('.cmd', 'MetaflacCommandFactory'),
    'NM3U8DLRECommandFactory': ('.cmd', 'NM3U8DLRECommandFactory'),
    'MP4BoxCommandFactory': ('.cmd', 'MP4BoxCommandFactory'),
    'Mp4DecryptCommandFactory': ('.cmd', 'Mp4DecryptCommandFactory'),
    'AmdecryptCommandFactory': ('.cmd', 'AmdecryptCommandFactory'),
    'FFprobeAudioCodecCommand': ('.cmd', 'FFprobeAudioCodecCommand'),
    'ExtractAudioFromVideoFFmpegCommand': ('.cmd', 'ExtractAudioFromVideoFFmpegCommand'),
    'ConvertImageToJpegFFmpegCommand': ('.cmd', 'ConvertImageToJpegFFmpegCommand'),
    'FFmpegDecryptRemuxCommand': ('.cmd', 'FFmpegDecryptRemuxCommand'),
    'MetaflacBlockCommand': ('.cmd', 'MetaflacBlockCommand'),
    'MetaflacListPictureCommand': ('.cmd', 'MetaflacListPictureCommand'),
    'MetaflacRemovePictureCommand': ('.cmd', 'MetaflacRemovePictureCommand'),
    'MetaflacExportPictureCommand': ('.cmd', 'MetaflacExportPictureCommand'),
    'MetaflacImportPictureCommand': ('.cmd', 'MetaflacImportPictureCommand'),
    'NM3U8DLREDownloadCommand': ('.cmd', 'NM3U8DLREDownloadCommand'),
    'MP4BoxAddCommand': ('.cmd', 'MP4BoxAddCommand'),
    'Mp4DecryptCommand': ('.cmd', 'Mp4DecryptCommand'),
    'AmdecryptCommand': ('.cmd', 'AmdecryptCommand'),
}


def __getattr__(name: str):
    if name in _LAZY_UTILS:
        rel_mod, attr_name = _LAZY_UTILS[name]
        obj = getattr(importlib.import_module(rel_mod, package=__name__), attr_name)
        globals()[name] = obj
        return obj
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")