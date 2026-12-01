"""Builds assets/publication-presets.json and assets/platform-sources.json.

Source of truth for the catalog data of TS-PUBLICATION-FORMATS-001. Facts come from the
archived research (research-raw/*.json, collected 2026-12-01 from official documentation);
claims/quotes in the source registry are copied from that archive, never typed by hand.
Re-run after editing: python tools/build_catalog.py
"""
import glob
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT.parent / 'TS-PUBLICATION-FORMATS-001' / 'research-raw'  # research is reused, not repeated
OUT = ROOT / 'candidate' / 'formatos-boceto' / 'assets'
VERIFIED = '2026-12-01'
CATALOG_VERSION = '2026.12.01-rc.2'
CLS = {'R': 'official_required', 'S': 'official_supported', 'C': 'official_recommended',
       'T': 'trazo_preset', 'U': 'unverified', 'P': 'user_preference'}

# ------------------------------------------------------------------ sources


def clean_url(raw):
    parts = urlsplit(raw.split()[0])
    path = parts.path.rstrip('/')
    return f'{parts.scheme}://{parts.netloc}{path}' if path else f'{parts.scheme}://{parts.netloc}/'


PUBLISHERS = {'support.google.com': 'Google/YouTube', 'help.vimeo.com': 'Vimeo', 'help.instagram.com': 'Instagram',
              'www.facebook.com': 'Meta', 'developers.facebook.com': 'Meta', 'ads.tiktok.com': 'TikTok',
              'developers.tiktok.com': 'TikTok', 'support.tiktok.com': 'TikTok', 'www.tiktok.com': 'TikTok',
              'lf-tt4b.tiktokcdn.com': 'TikTok', 'www.linkedin.com': 'LinkedIn', 'help.pinterest.com': 'Pinterest',
              'community.pinterest.biz': 'Pinterest', 'support.reddithelp.com': 'Reddit',
              'business.reddithelp.com': 'Reddit', 'www.business.reddit.com': 'Reddit', 'docs.x.com': 'X',
              'help.x.com': 'X', 'faq.whatsapp.com': 'WhatsApp', 'businesshelp.snapchat.com': 'Snap',
              'help.snapchat.com': 'Snap', 'developers.snap.com': 'Snap', 'newsroom.snap.com': 'Snap',
              'support.microsoft.com': 'Microsoft', 'www.w3.org': 'W3C', 'github.com': 'x264 (mirror)',
              'ffmpeg.org': 'FFmpeg'}
SOURCES = {}
for path in sorted(glob.glob(str(RAW / '*.json'))):
    for raw_preset in json.loads(Path(path).read_text(encoding='utf-8')):
        for item in raw_preset['datos']:
            url = item.get('url') or ''
            if not url.startswith('http'):
                continue
            key = clean_url(url)
            host = urlsplit(key).netloc
            publisher = PUBLISHERS.get(host, host)
            if host == 'support.google.com':
                publisher = {'google-ads': 'Google Ads', 'docs': 'Google Docs Editors'}.get(urlsplit(key).path.split('/')[1], 'YouTube')
            entry = SOURCES.setdefault(key, {'url': key, 'publisher': publisher, 'claims': [],
                                             'archive': Path(path).name})
            quote = item.get('cita') or ''
            if quote and not quote.startswith('('):
                entry['claims'].append({'field': item['campo'], 'value': str(item['valor'])[:160],
                                        'quote': quote, 'agent_class': item['clase']})
            elif item['clase'] == 'NO_VERIFICADO':
                entry['claims'].append({'field': item['campo'], 'value': 'searched, not found',
                                        'quote': None, 'agent_class': 'NO_VERIFICADO'})
for url, entry in SOURCES.items():
    host = urlsplit(url).netloc
    entry['kind'] = ('standard' if host == 'www.w3.org' else 'implementation' if host in ('github.com', 'ffmpeg.org')
                     else 'official_doc')
    tail = re.sub(r'[^a-z0-9]+', '-', '/'.join(urlsplit(url).path.lower().split('/')[-2:])).strip('-')[-44:].strip('-') or 'root'
    entry['id'] = f"{re.sub(r'[^a-z0-9]+', '-', entry['publisher'].lower()).strip('-')}-{tail}"
taken = {}
for url, entry in SOURCES.items():
    taken.setdefault(entry['id'], []).append(url)
for base, urls in taken.items():
    if len(urls) > 1:
        for url in urls:
            SOURCES[url]['id'] = f"{base}-{hashlib.sha256(url.encode()).hexdigest()[:6]}"
ids = [e['id'] for e in SOURCES.values()]
assert len(ids) == len(set(ids)), 'source id collision'


def sid(token):
    """Resolve a unique URL fragment to a source id (None for internal)."""
    if token in (None, 'trazo'):
        return 'trazo-internal'
    hits = [e['id'] for url, e in SOURCES.items() if token in url]
    assert len(hits) == 1, f'source token {token!r} matched {hits}'
    return hits[0]


# ------------------------------------------------------------------ helpers

def D(w, h, cls, src, note=None, exception=False, ratio=None):
    node = {'width': w, 'height': h, 'class': CLS[cls], 'source': sid(src)}
    if ratio:
        node['aspect_ratio'] = ratio
    if exception:
        node['ratio_exception'] = True
    if note:
        node['note'] = note
    return node


def F(values, cls, src, note=None):
    node = {'value': values, 'class': CLS[cls], 'source': sid(src)}
    if note:
        node['note'] = note
    return node


def DUR(mn, mx, cls, src, note=None):
    node = {'min': mn, 'max': mx, 'class': CLS[cls], 'source': sid(src)}
    if note:
        node['note'] = note
    return node


def FPS(recommended, supported, cls, src, note=None):
    node = {'recommended': recommended, 'supported': supported, 'class': CLS[cls], 'source': sid(src)}
    if note:
        node['note'] = note
    return node


def SIZE(mb, cls, src, note=None):
    node = {'value': mb, 'class': CLS[cls], 'source': sid(src)}
    if note:
        node['note'] = note
    return node


def zone(zid, context, basis, src, canvas, top, bottom, left, right, note, applies, derivation, frac=False):
    w, h = canvas
    if frac:
        l, t, r, b = left, top, 1 - right, 1 - bottom
    else:
        l, t, r, b = left / w, top / h, 1 - right / w, 1 - bottom / h
    rect = [round(l, 6), round(t, 6), round(r, 6), round(b, 6)]
    strips = [('top', [0, 0, 1, rect[1]]), ('bottom', [0, rect[3], 1, 1]),
              ('left', [0, rect[1], rect[0], rect[3]]), ('right', [rect[2], rect[1], 1, rect[3]])]
    return {'id': zid, 'context': context, 'basis': basis, 'source': sid(src) if basis == 'official' else 'trazo-internal',
            'reference_canvas': None if frac else {'width': w, 'height': h}, 'safe_rect': rect,
            'unsafe': [{'name': n, 'rect': [round(v, 6) for v in r_]} for n, r_ in strips if r_[2] > r_[0] and r_[3] > r_[1]],
            'applies_to': applies, 'derivation': derivation, 'note': note}


ZONES = [
    zone('trazo-vertical-9x16-conservative', 'organic', 'trazo_recommendation', None, (1080, 1920), 0.14, 0.35, 0.11, 0.11,
         'TrazoStudio recommendation, NOT an official platform rule. Conservative, non-binding reference for 9:16 organic video without an official zone. The agent decides which elements need protection (usually face, text, key action); anatomy, accessories or the whole ink envelope may extend beyond it. Exceeding it is a warning, never a reason to crop.',
         ['youtube-shorts', 'instagram-reels', 'instagram-stories', 'facebook-reels', 'facebook-stories', 'tiktok-video',
          'tiktok-photo-post', 'tiktok-cover', 'snapchat-story', 'snapchat-spotlight', 'whatsapp-status',
          'generic-vertical', 'vimeo-video-vertical'],
         'Union of the published official vertical-video zones: top 14% (Meta ads 14%; Pinterest 270/1920), bottom 35% (Meta and Snap ads 35%; TikTok ads 660/1920 = 34.4%), symmetric sides 11% (TikTok ads 120/1080). Pinterest and LinkedIn publish larger right or bottom margins for their own interface.',
         frac=True),
    zone('trazo-margin-5pct', 'organic', 'trazo_recommendation', None, (1000, 1000), 0.05, 0.05, 0.05, 0.05,
         'TrazoStudio recommendation, NOT an official rule: the experimental 5% outer margin of formatos-y-composicion, used where no zone is published. Non-binding; exceeding it is a warning, never a reason to crop.',
         ['youtube-video-fullhd', 'generic-square', 'generic-horizontal', 'instagram-feed-square'],
         'Experimental objective already used by formatos-y-composicion (5% of each side); not a validated threshold.', frac=True),
    zone('meta-ads-vertical-9x16', 'ad', 'official', 'ads-guide/update/video/instagram-reels', (1080, 1920), 0.14, 0.35, 0.06, 0.06,
         'Meta Ads Guide safe zone for 9:16 placements (Reels and Stories ads). ADS ONLY; reference, do not apply to organic posts.',
         ['instagram-reels', 'instagram-stories', 'facebook-reels', 'facebook-stories'],
         'Official percentages 14% top, 35% bottom, 6% each side; the wording is "roughly".', frac=True),
    zone('tiktok-ads-infeed-9x16', 'ad', 'official', 'tiktokcdn.com', (1080, 1920), 240, 660, 120, 120,
         'TikTok In-Feed ads safe zone. ADS ONLY. TikTok publishes no organic safe zone.', ['tiktok-video', 'tiktok-cover'],
         'Pixels measured by the researcher on the official PNG (2880x5120, same 9:16) rescaled to 1080x1920; the page states the zone depends on dimension, caption and format.'),
    zone('snap-ads-9x16', 'ad', 'official', 'snapchat.com/s/article/safe-zones', (1080, 1920), 0.10, 0.35, 0.06, 0.06,
         'Snap Ads safe zone. ADS ONLY; Snap publishes no organic safe zone.', ['snapchat-story', 'snapchat-spotlight'],
         'Official diagram: 10% top, 6% sides, 35% bottom (45% bottom and 15% right inside the icon area). Best-practice pages also cite 150 px top and 330 px bottom.', frac=True),
    zone('linkedin-vertical-video-9x16', 'organic', 'official', 'answer/a7486279', (1080, 1920), 260, 560, 112, 210,
         'LinkedIn official "Video safe zones" diagram for vertical video (organic).', ['linkedin-video-vertical'],
         'Pixels read from the official diagram on a 1080x1920 canvas by the researcher.'),
    zone('pinterest-pin-fullscreen-9x16', 'organic', 'official', 'review-pin-specs', (1080, 1920), 270, 790, 65, 195,
         'Pinterest "Review Pin specs" overlay margins for full-screen Pins.', ['pinterest-pin-video'],
         'The page gives top 270, left 65, right 195, bottom 790 px; it does not declare the canvas, the researcher associated it with the 1080x1920 full-screen Pin.'),
    zone('youtube-ads-vertical-9x16', 'ad', 'official', 'answer/13547298', (1080, 1920), 289, 674, 48, 194,
         'Google Ads vertical video safe-area template (YouTube Shorts ads). ADS ONLY; YouTube publishes no organic Shorts zone.',
         ['youtube-shorts'], 'Measured by the researcher on the official PNG template (+/-2 px); not published as text.'),
    zone('youtube-ads-horizontal-16x9', 'ad', 'official', 'answer/13547298', (1920, 1080), 183, 388, 38, 164,
         'Google Ads horizontal video safe-area template. ADS ONLY. Conservative common rectangle of a stepped area.',
         ['youtube-video-fullhd'], 'Researcher measurement of the official 1920x1080 PNG: sides x 38-1756, y 183-692; the centre tract rises to y 39.'),
]
banner = zone('youtube-banner-text-safe', 'organic', 'official', 'answer/10456525', (2048, 1152), 0, 0, 0, 0,
              'YouTube channel banner: area for text and logos visible on every device.', ['youtube-channel-banner'],
              'Official size 1235x338 px at the minimum 2048x1152. The centred position is INFERRED; YouTube gives no coordinates and no figure for 2560x1440.')
bx0, by0 = (2048 - 1235) / 2 / 2048, (1152 - 338) / 2 / 1152
banner['safe_rect'] = [round(bx0, 6), round(by0, 6), round(1 - bx0, 6), round(1 - by0, 6)]
banner['unsafe'] = [{'name': 'top', 'rect': [0, 0, 1, banner['safe_rect'][1]]},
                    {'name': 'bottom', 'rect': [0, banner['safe_rect'][3], 1, 1]},
                    {'name': 'left', 'rect': [0, banner['safe_rect'][1], banner['safe_rect'][0], banner['safe_rect'][3]]},
                    {'name': 'right', 'rect': [banner['safe_rect'][2], banner['safe_rect'][1], 1, banner['safe_rect'][3]]}]
ZONES.append(banner)

VERT = 'trazo-vertical-9x16-conservative'
MARGIN = 'trazo-margin-5pct'

YT_FORMATS = F(['mov', 'mpeg-1', 'mpeg-2', 'mp4', 'mpg', 'avi', 'wmv', 'mpegps', 'flv', '3gpp', 'webm', 'dnxhr', 'prores',
                'cineform', 'hevc'], 'S', 'troubleshooter/2888402')
YT_FPS = FPS('keep the recording frame rate', [24, 25, 30, 48, 50, 60], 'C', 'answer/1722171',
             'common rates; other rates are acceptable')

PRESETS = []
PLATFORMS = {
    'youtube': {'name': 'YouTube', 'aliases': ['youtube', 'yt', 'you tube'], 'default_preset': 'youtube-video-fullhd'},
    'vimeo': {'name': 'Vimeo', 'aliases': ['vimeo'], 'default_preset': 'vimeo-video'},
    'instagram': {'name': 'Instagram', 'aliases': ['instagram', 'insta', 'ig'], 'default_preset': 'instagram-reels'},
    'facebook': {'name': 'Facebook', 'aliases': ['facebook', 'fb'], 'default_preset': 'facebook-feed'},
    'tiktok': {'name': 'TikTok', 'aliases': ['tiktok', 'tik tok'], 'default_preset': 'tiktok-video'},
    'linkedin': {'name': 'LinkedIn', 'aliases': ['linkedin'], 'default_preset': 'linkedin-image-post'},
    'pinterest': {'name': 'Pinterest', 'aliases': ['pinterest'], 'default_preset': 'pinterest-pin-image'},
    'reddit': {'name': 'Reddit', 'aliases': ['reddit'], 'default_preset': 'reddit-post'},
    'x': {'name': 'X (Twitter)', 'aliases': ['twitter', 'x twitter', 'tuit', 'tweet'], 'default_preset': 'x-post-image'},
    'whatsapp': {'name': 'WhatsApp', 'aliases': ['whatsapp', 'wasap'], 'default_preset': 'whatsapp-status'},
    'snapchat': {'name': 'Snapchat', 'aliases': ['snapchat', 'snap'], 'default_preset': 'snapchat-story'},
    'presentations': {'name': 'Presentations', 'aliases': [], 'default_preset': None},
    'whiteboard': {'name': 'Whiteboard animation', 'aliases': [], 'default_preset': None},
    'file-format': {'name': 'File formats', 'aliases': [], 'default_preset': None},
    'generic': {'name': 'Generic', 'aliases': [], 'default_preset': None},
}
KEEP_EMPTY = ('recommended_resolution', 'safe_zones', 'aliases', 'constraints')


def preset(pid, name, platform, placement, content, ratio, aliases, status='verified', context='organic', rec=None,
           alts=(), minimum=None, maximum=None, formats=None, duration=None, fps=None, size=None, zones=(),
           constraints=(), physical=None, family=None, orientations=None):
    p, q = (int(v) for v in ratio.split(':'))
    item = {'id': pid, 'name': name, 'platform': platform, 'placement': placement, 'content_type': content,
            'context': context, 'aspect_ratio': ratio,
            'orientation': 'square' if p == q else 'portrait' if q > p else 'landscape',
            'recommended_resolution': rec, 'alternative_resolutions': list(alts), 'min_dimensions': minimum,
            'max_dimensions': maximum, 'file_formats': formats, 'duration_s': duration, 'fps': fps,
            'max_file_size_mb': size, 'physical_size': physical, 'safe_zones': list(zones),
            'constraints': list(constraints), 'aliases': aliases, 'verification_status': status,
            'resolution_family': family, 'accepted_orientations': orientations}
    PRESETS.append({k: v for k, v in item.items() if v not in (None, []) or k in KEEP_EMPTY})


def exact(w, h, ratio):
    p, q = (int(v) for v in ratio.split(':'))
    return w * q == h * p


# ---- YouTube
preset('youtube-shorts', 'YouTube Shorts', 'youtube', 'shorts', 'video', '9:16',
       ['youtube shorts', 'yt shorts', 'short de youtube', 'shorts de youtube', 'youtube short', 'shorts'],
       status='partially_verified',
       rec=D(1080, 1920, 'T', 'answer/13547298', 'Google Ads publishes 1080x1920 as the vertical video spec; the organic Shorts pages only state a 1080p maximum'),
       alts=[D(720, 1280, 'T', 'answer/13547298', 'Google Ads minimum for vertical video; not an organic requirement')],
       maximum=D(1080, 1920, 'R', 'answer/10059070', '"maximum resolution of 1080p"; read as 1080x1920 for vertical video'),
       formats=YT_FORMATS, duration=DUR(None, 180, 'R', 'answer/12779649', 'up to 3 minutes; confirmed by answer/12921536 and answer/10059070'), fps=YT_FPS,
       size=SIZE(262144, 'R', 'answer/71673', 'general upload limit 256 GB or 12 h; Shorts has no specific limit'),
       zones=[VERT, 'youtube-ads-vertical-9x16'],
       orientations=F(['portrait', 'square'], 'R', 'answer/12779649', '"With a square or vertical aspect ratio"'),
       constraints=['Official organic requirement: "square or vertical aspect ratio" (answer/12779649)',
                    'Maximum resolution 1080p (answer/10059070)',
                    'No official organic safe zone exists; the TrazoStudio zone is a recommendation',
                    'The Google Ads Shorts ad spec limits feed playback to 60 s; that is advertising, not organic'])
for pid, label, w, h, aliases, family in (
        ('youtube-video-hd', 'YouTube video HD 720p', 1280, 720, ['youtube hd', 'youtube 720p'], 'hd'),
        ('youtube-video-fullhd', 'YouTube video Full HD 1080p', 1920, 1080,
         ['youtube full hd', 'youtube 1080p', 'video de youtube', 'youtube video',
          'video horizontal de youtube', 'youtube horizontal'], 'fullhd'),
        ('youtube-video-qhd', 'YouTube video QHD 1440p', 2560, 1440, ['youtube qhd', 'youtube 1440p'], 'qhd'),
        ('youtube-video-4k', 'YouTube video 4K 2160p', 3840, 2160, ['youtube 4k', 'youtube 2160p'], '4k')):
    ladder = ((3840, 2160), (2560, 1440), (1280, 720), (854, 480), (640, 360), (426, 240), (7680, 4320))
    preset(pid, label, 'youtube', 'video', 'video', '16:9', aliases, family=family,
           rec=D(w, h, 'C', 'answer/6375112', 'resolution listed by YouTube for the default 16:9 aspect ratio'),
           alts=([D(a, b, 'C', 'answer/6375112', None if exact(a, b, '16:9') else 'official value; rounded 16:9',
                    exception=not exact(a, b, '16:9')) for a, b in ladder] if pid == 'youtube-video-fullhd' else []),
           formats=YT_FORMATS, duration=DUR(None, 43200, 'R', 'answer/71673', 'maximum 12 h or 256 GB; 15 minutes by default for unverified accounts'), fps=YT_FPS,
           size=SIZE(262144, 'R', 'answer/71673', '256 GB or 12 hours, whichever is less'),
           zones=[MARGIN, 'youtube-ads-horizontal-16x9'] if pid == 'youtube-video-fullhd' else [],
           constraints=['16:9 is the standard aspect ratio on computers; other ratios are accepted and the player adapts',
                        'Avoid adding padding or black bars directly to the video (answer/6375112)',
                        'MP4, H.264 High Profile, progressive, 4:2:0 recommended (answer/1722171)']
           + (['Viewing 4K in 4K needs a browser or device with VP9'] if pid == 'youtube-video-4k' else []))
preset('youtube-thumbnail', 'YouTube video thumbnail', 'youtube', 'thumbnail', 'image', '16:9',
       ['miniatura de youtube', 'thumbnail', 'youtube thumbnail'],
       rec=D(3840, 2160, 'C', 'answer/72431'), minimum=D(640, None, 'C', 'answer/72431', 'minimum width 640 px for videos'),
       formats=F(['jpg', 'png'], 'C', 'answer/72431', '"image formats such as JPG or PNG"; not a closed list'),
       size=SIZE(50, 'C', 'answer/72431', '50 MB for video thumbnails'),
       constraints=['16:9 aspect ratio recommended', 'Requires a verified account; a daily upload limit applies', 'The Google Ads thumbnail spec differs (1280x720, under 2 MB) and is advertising only'])
preset('youtube-thumbnail-shorts', 'YouTube Shorts thumbnail', 'youtube', 'thumbnail-shorts', 'image', '9:16',
       ['miniatura de short', 'miniatura de shorts', 'shorts thumbnail', 'youtube shorts thumbnail'],
       rec=D(2160, 3840, 'C', 'answer/72431'), minimum=D(None, 640, 'C', 'answer/72431', 'minimum height 640 px for Shorts'),
       formats=F(['jpg', 'png'], 'C', 'answer/72431'), size=SIZE(50, 'C', 'answer/72431', 'desktop; the page gives mobile limits only for video and podcasts'))
preset('youtube-channel-banner', 'YouTube channel banner', 'youtube', 'channel-banner', 'image', '16:9',
       ['banner de youtube', 'banner de canal', 'cabecera de youtube', 'youtube banner', 'channel art'],
       rec=D(2560, 1440, 'C', 'answer/10456525', 'recommended especially for TV'), minimum=D(2048, 1152, 'C', 'answer/10456525'),
       formats=F(['jpg', 'png'], 'U', 'answer/10456525', 'file formats are not listed on the official page'),
       size=SIZE(6, 'C', 'answer/10456525', '6 MB or smaller (the Spanish page words it as a recommendation)'),
       zones=['youtube-banner-text-safe'], status='partially_verified',
       constraints=['Cropped on certain views and devices', 'Safe area for text and logos is 1235x338 px at 2048x1152; no figure is published for 2560x1440', 'Maximum dimensions are not documented'])
preset('youtube-channel-avatar', 'YouTube channel profile picture', 'youtube', 'channel-avatar', 'image', '1:1',
       ['foto de perfil de youtube', 'avatar de youtube', 'logo de canal de youtube', 'youtube avatar'],
       formats=F(['jpg', 'gif', 'bmp', 'png'], 'R', 'answer/10456525', 'animated GIFs are not allowed'),
       size=SIZE(15, 'R', 'answer/10456525'), status='partially_verified',
       constraints=['Renders at 98x98 px; a square or round image is recommended', 'No recommended upload resolution is documented (800x800, common in third-party sites, is not official)'])
# ---- Vimeo
preset('vimeo-video', 'Vimeo video', 'vimeo', 'video', 'video', '16:9', ['video de vimeo', 'vimeo video'],
       rec=D(1920, 1080, 'C', '12426043233169'),
       alts=[D(1280, 720, 'C', '12426043233169'), D(2560, 1440, 'C', '12426043233169'), D(3840, 2160, 'C', '12426043233169')],
       formats=F(['mp4', 'mov'], 'S', '12426058107409', 'a variety of types; MP4 and MOV preferred'),
       duration=DUR(None, 86400, 'R', '18774922216721', 'uploads longer than 24 hours are not supported'),
       fps=FPS('native constant frame rate', [23.98, 24, 25, 29.97, 30, 50, 59.94, 60], 'C', '12426043233169', 'above 60 fps Vimeo reduces the rate'),
       size=SIZE(204800, 'C', '12426058107409', 'advisory: keep files under 200 GB; not a hard limit'),
       constraints=['Other documented shapes: 4:3 640x480, 17:9 4096x2160 and 8192x4320, 2:1 4096x2048', 'H.264 supports up to 4K; H.265 up to 8K', 'Square pixels (1:1) recommended', 'Every video is displayed at its correct aspect ratio'])
preset('vimeo-video-vertical', 'Vimeo vertical video', 'vimeo', 'video-vertical', 'video', '9:16', ['vimeo vertical', 'vimeo 9:16'],
       status='partially_verified', rec=D(1080, 1920, 'S', '12426488754449', 'aspect option of the Vimeo editor, not an upload requirement'),
       alts=[D(720, 1280, 'S', '12426488754449')], formats=F(['mp4', 'mov'], 'S', '12426058107409'), zones=[VERT],
       constraints=['The Vimeo upload help lists no vertical specification; 9:16 appears only in the editor aspect-ratio options'])
preset('vimeo-thumbnail', 'Vimeo video thumbnail', 'vimeo', 'thumbnail', 'image', '16:9', ['miniatura de vimeo', 'vimeo thumbnail'],
       status='partially_verified',
       rec=D(1920, 1080, 'T', '12426471350289', 'Vimeo recommends the exact dimensions of the video; 1920x1080 assumes a Full HD video'),
       formats=F(['jpg', 'jpeg', 'gif', 'bmp', 'tiff', 'png'], 'S', '12426471350289', 'animated GIFs are not supported'),
       constraints=['At least 80% of the image must have alpha above 250 (opaque)', 'Maximum size and minimum dimensions are not documented'])
# ---- Instagram
preset('instagram-reels', 'Instagram Reels', 'instagram', 'reels', 'video', '9:16',
       ['instagram reels', 'reel de instagram', 'reels de instagram', 'ig reels', 'ig reel', 'reel instagram'],
       status='partially_verified',
       rec=D(1080, 1920, 'T', 'ig-user/media', 'API recommends 9:16 and a maximum width of 1920; Meta documents 1440x2560 only for ads'),
       minimum=D(720, None, 'C', 'help.instagram.com/1038071743007909', 'minimum resolution 720 px'),
       maximum=D(1920, None, 'R', 'ig-user/media', 'maximum width when publishing through the API'),
       formats=F(['mp4', 'mov'], 'S', 'ig-user/media', 'publishing API'),
       duration=DUR(3, 1200, 'S', 'help.instagram.com/2720958398006062', 'app up to 20 minutes; API 3 s-15 min; over 3 minutes is not recommended to new audiences'),
       fps=FPS(30, {'min': 23, 'max': 60}, 'C', 'help.instagram.com/1038071743007909', 'help asks for at least 30 fps; the publishing API accepts 23-60'),
       size=SIZE(300, 'R', 'ig-user/media', 'API upload limit; the app limit is not documented'),
       zones=[VERT, 'meta-ads-vertical-9x16'],
       constraints=['Accepted aspect ratio 1.91:1 to 9:16 (help.instagram.com/1038071743007909)', 'No organic safe zone is published; the 14/35/6 % figures belong to ads',
                    'Cover photo recommended 420x654 px (1:1.55); a non-9:16 cover is cropped'])
preset('instagram-stories', 'Instagram Stories', 'instagram', 'stories', 'video', '9:16',
       ['historia de instagram', 'historias de instagram', 'instagram stories', 'instagram story', 'story de instagram', 'stories de instagram', 'ig stories'],
       status='partially_verified', rec=D(1080, 1920, 'T', 'content-publishing', 'API recommends 9:16; organic pixel sizes are not documented'),
       maximum=D(1920, None, 'R', 'ig-user/media', 'maximum video width through the API'),
       formats=F(['mp4', 'mov', 'jpg'], 'S', 'content-publishing', 'publishing API: JPEG images, MOV/MP4 video'),
       duration=DUR(3, 60, 'R', 'content-publishing', 'publishing API; the in-app limit is not documented'),
       fps=FPS(None, {'min': 23, 'max': 60}, 'S', 'content-publishing'), size=SIZE(100, 'R', 'content-publishing', 'API video limit; images 8 MB'),
       zones=[VERT, 'meta-ads-vertical-9x16'], constraints=['No organic safe zone is published; the 14/35/6 % figures belong to ads'])
preset('instagram-feed-square', 'Instagram feed 1:1', 'instagram', 'feed-square', 'image', '1:1',
       ['feed cuadrado', 'instagram cuadrado', 'post cuadrado de instagram', 'publicacion cuadrada de instagram'],
       rec=D(1080, 1080, 'S', 'help.instagram.com/1631821640426723', 'photos are shared up to 1080 px wide'),
       minimum=D(320, None, 'S', 'help.instagram.com/1631821640426723', 'narrower photos are enlarged to 320 px'),
       maximum=D(1080, None, 'S', 'help.instagram.com/1631821640426723', 'wider photos are reduced to 1080 px (the API accepts up to 1440)'),
       formats=F(['jpg', 'png', 'heic'], 'S', 'help.instagram.com/269314186824048', 'the publishing API accepts JPEG only (8 MB)'), zones=[MARGIN],
       constraints=['Photo aspect ratio range 1.91:1 to 3:4 in the help; 4:5 to 1.91:1 through the API'])
preset('instagram-feed-portrait', 'Instagram feed 4:5', 'instagram', 'feed-portrait', 'image', '4:5',
       ['feed vertical de instagram', 'instagram 4:5', 'instagram vertical', 'feed vertical'], status='partially_verified',
       rec=D(1080, 1350, 'T', 'help.instagram.com/1631821640426723', 'inside the official 1080-wide range (566-1440 px tall)'),
       minimum=D(320, None, 'S', 'help.instagram.com/1631821640426723'), maximum=D(1080, None, 'S', 'help.instagram.com/1631821640426723'),
       formats=F(['jpg', 'png', 'heic'], 'S', 'help.instagram.com/269314186824048'), zones=[MARGIN],
       constraints=['4:5 is the tallest ratio the publishing API accepts'])
preset('instagram-feed-portrait-3x4', 'Instagram feed 3:4', 'instagram', 'feed-portrait-3x4', 'image', '3:4',
       ['instagram 3:4', 'feed 3:4 de instagram'], status='partially_verified',
       rec=D(1080, 1440, 'S', 'help.instagram.com/1631821640426723', 'upper limit of the help range; not accepted through the API'),
       formats=F(['jpg', 'png', 'heic'], 'S', 'help.instagram.com/269314186824048'), zones=[MARGIN])
preset('instagram-feed-landscape', 'Instagram feed 1.91:1', 'instagram', 'feed-landscape', 'image', '191:100',
       ['feed horizontal de instagram', 'instagram horizontal', 'instagram 1.91:1', 'feed horizontal'],
       rec=D(1080, 566, 'S', 'help.instagram.com/1631821640426723', 'official example height 566 px for the 1.91:1 limit (rounded)', exception=True),
       formats=F(['jpg', 'png', 'heic'], 'S', 'help.instagram.com/269314186824048'), zones=[MARGIN],
       constraints=['16:9 (1.78:1) lies inside the range but no official pixel size is published'])
preset('instagram-carousel', 'Instagram carousel', 'instagram', 'carousel', 'image', '4:5',
       ['carrusel de instagram', 'instagram carousel', 'carrusel', 'carousel', 'carrusel de fotos'],
       status='partially_verified', rec=D(1080, 1350, 'T', 'help.instagram.com/1631821640426723', '4:5 uses the most feed space'),
       alts=[D(1080, 1080, 'S', 'help.instagram.com/1631821640426723', ratio='1:1')],
       formats=F(['jpg', 'png', 'heic'], 'S', 'help.instagram.com/269314186824048'), zones=[MARGIN],
       constraints=['Up to 20 items', 'All items must share the same orientation (required)', 'Through the API items are cropped to the first image (1:1 by default)'])
# ---- Facebook
preset('facebook-reels', 'Facebook Reels', 'facebook', 'reels', 'video', '9:16', ['facebook reels', 'reel de facebook', 'reels de facebook', 'fb reels'],
       status='partially_verified', rec=D(1080, 1920, 'C', 'reels-publishing', 'API recommended size; the help only says 1080p'),
       minimum=D(540, 960, 'R', 'reels-publishing', 'API'), formats=F(['mp4'], 'C', 'business/help/1197310377458196', 'H.264/H.265 (VP9 and AV1 also accepted)'),
       duration=DUR(3, 90, 'R', 'reels-publishing', 'publishing API; the app accepts any duration'), fps=FPS(None, {'min': 24, 'max': 60}, 'C', 'business/help/1197310377458196'),
       zones=[VERT, 'meta-ads-vertical-9x16'], constraints=['Vertical is recommended', 'No organic safe zone is published'])
preset('facebook-stories', 'Facebook Stories', 'facebook', 'stories', 'video', '9:16', ['historia de facebook', 'historias de facebook', 'facebook stories', 'facebook story', 'story de facebook'],
       status='partially_verified', rec=D(1080, 1920, 'R', 'page-stories-api', 'Page Stories API video'),
       minimum=D(540, 960, 'R', 'page-stories-api'), formats=F(['mp4', 'jpeg', 'bmp', 'png', 'gif', 'tiff'], 'R', 'page-stories-api', 'video MP4 recommended; photos 10 MB'),
       duration=DUR(None, 60, 'R', 'page-stories-api'), fps=FPS(None, {'min': 24, 'max': 60}, 'R', 'page-stories-api'), size=SIZE(10, 'R', 'page-stories-api', 'photos'),
       zones=[VERT, 'meta-ads-vertical-9x16'], constraints=['Organic Page Stories are documented only for the API'])
preset('facebook-feed', 'Facebook feed', 'facebook', 'feed', 'image', '4:5', ['feed de facebook', 'publicacion de facebook', 'facebook post', 'post de facebook', 'facebook feed'],
       status='unverified', rec=D(1080, 1350, 'T', 'update/image/facebook-feed', 'Meta documents 1440x1800 4:5 only for feed ads; no organic ratio or size is published'),
       zones=[MARGIN], constraints=['Organic feed specifications were not found on official pages', 'The ad spec (4:5, 1440x1800, 30 MB) is not applied to organic posts'])
preset('facebook-cover', 'Facebook Page cover', 'facebook', 'cover', 'image', '16:9', ['portada de facebook', 'facebook cover', 'cover de facebook', 'portada de pagina de facebook'],
       status='partially_verified',
       rec=D(851, 315, 'C', 'www.facebook.com/help/125379114252045', 'official example 851x315 px; it is 2.70:1 and contradicts the 16:9 desktop ratio on the same page', exception=True),
       minimum=D(400, 150, 'C', 'www.facebook.com/help/125379114252045'), formats=F(['jpg', 'png'], 'C', 'www.facebook.com/help/125379114252045', 'sRGB JPG; PNG when it has a logo or text'),
       size=SIZE(0.1, 'C', 'www.facebook.com/help/125379114252045', 'under 100 KB loads fastest'),
       constraints=['The official page states 16:9 on desktop and 2.4:1 on mobile', 'The profile picture overlaps the cover by about 40 px on mobile', 'Personal-profile covers must be at least 720 px wide'])
# ---- TikTok
preset('tiktok-video', 'TikTok vertical video', 'tiktok', 'video', 'video', '9:16', ['video de tiktok', 'tiktok video'],
       status='partially_verified', rec=D(1080, 1920, 'T', 'creative-best-practices', 'no organic recommendation exists; TikTok ads recommend 9:16 at 540x960 or more'),
       alts=[D(720, 1280, 'T', 'creative-best-practices')], minimum=D(360, 360, 'S', 'content-posting-api-media-transfer-guide', 'API'),
       maximum=D(4096, 4096, 'S', 'content-posting-api-media-transfer-guide', 'API'),
       formats=F(['mp4', 'webm', 'mov'], 'S', 'content-posting-api-media-transfer-guide', 'MP4 recommended; H.264 recommended'),
       duration=DUR(None, 3600, 'S', 'camera-tools', 'app upload up to 60 minutes; API 3-10 minutes depending on the account'),
       fps=FPS(None, {'min': 23, 'max': 60}, 'S', 'content-posting-api-media-transfer-guide'),
       size=SIZE(4096, 'S', 'content-posting-api-media-transfer-guide', 'API 4 GB; TikTok Studio web 30 GB; the mobile app limit is not documented'),
       zones=[VERT, 'tiktok-ads-infeed-9x16'], constraints=['TikTok publishes no organic safe zone; ad zones are reference only', 'TikTok Studio on the web also accepts horizontal video'])
preset('tiktok-photo-post', 'TikTok photo post', 'tiktok', 'photo-post', 'image', '9:16', ['fotos de tiktok', 'publicacion de fotos de tiktok', 'tiktok photo', 'carrusel de tiktok'],
       status='partially_verified', rec=D(1080, 1920, 'T', 'content-posting-api-media-transfer-guide', 'API maximum is 1080p; no organic aspect ratios are published'),
       formats=F(['jpeg', 'webp'], 'S', 'content-posting-api-media-transfer-guide', 'documented for the API'), size=SIZE(20, 'S', 'content-posting-api-media-transfer-guide', 'per image, API'),
       zones=[VERT], constraints=['Up to 35 photos per post', 'The carousel-ad specs (1200x628, 640x640, 720x1280) are advertising only'])
preset('tiktok-cover', 'TikTok video cover', 'tiktok', 'cover', 'image', '9:16', ['portada de tiktok', 'tiktok cover', 'cover de tiktok'],
       status='partially_verified', rec=D(1080, 1920, 'C', 'high-quality-video-covers'), zones=[VERT],
       constraints=['Minimum size, format and weight are not published', 'Creator Academy only advises keeping the subject centred'])
# ---- LinkedIn
LI_VIDEO = dict(minimum=D(256, 144, 'R', 'answer/a7486279'), maximum=D(4096, 2304, 'R', 'answer/a7486279'),
                formats=F(['mp4', 'mov', 'webm', 'mkv'], 'S', 'answer/a570128', 'WebM not on iOS; MKV desktop only'),
                duration=DUR(3, 900, 'R', 'answer/a7486279', '3 s minimum on desktop, 2 s on mobile'),
                fps=FPS(None, {'min': 10, 'max': 60}, 'R', 'answer/a7486279'), size=SIZE(5120, 'R', 'answer/a7486279', '5 GB maximum, 75 KB minimum'))
preset('linkedin-image-post', 'LinkedIn image post', 'linkedin', 'image-post', 'image', '1:1', ['publicacion de linkedin', 'post de linkedin', 'imagen de linkedin', 'linkedin post', 'linkedin image'],
       rec=D(1080, 1080, 'C', 'answer/a527229', 'recommended width 1080 px'),
       alts=[D(1080, 1350, 'R', 'answer/a527229', '4:5 is the tallest ratio', ratio='4:5'), D(1200, 627, 'C', 'answer/a570368', 'link image 1.91:1', exception=True)],
       minimum=D(552, 276, 'R', 'answer/a527229'),
       formats=F(['jpeg', 'png', 'gif', 'webp', 'heic'], 'S', 'answer/a570128', 'HEIF/HEIC only on iOS'), size=SIZE(5, 'R', 'answer/a527229'), zones=[MARGIN],
       constraints=['Aspect ratio range 3:1 to 4:5', 'Up to 20 images; multi-image posts are limited to 4:5', 'Maximum resolution 36 megapixels'])
preset('linkedin-video-horizontal', 'LinkedIn horizontal video', 'linkedin', 'video-horizontal', 'video', '16:9', ['video de linkedin', 'video horizontal de linkedin', 'linkedin video'],
       status='partially_verified', rec=D(1920, 1080, 'T', 'answer/a7486279', 'LinkedIn publishes ranges only, no recommended resolution'), alts=[D(1280, 720, 'T', 'answer/a7486279')],
       zones=[MARGIN], constraints=['Accepted aspect ratio range 1:2.4 to 2.4:1'], **LI_VIDEO)
preset('linkedin-video-square', 'LinkedIn square video', 'linkedin', 'video-square', 'video', '1:1', ['video cuadrado de linkedin', 'linkedin video cuadrado'],
       status='partially_verified', rec=D(1080, 1080, 'T', 'answer/a7486279', 'no recommended resolution is published'), zones=[MARGIN], **LI_VIDEO)
preset('linkedin-video-vertical', 'LinkedIn vertical video', 'linkedin', 'video-vertical', 'video', '9:16', ['video vertical de linkedin', 'linkedin video vertical'],
       status='partially_verified', rec=D(1080, 1920, 'T', 'answer/a7486279', 'the official safe-zone diagram uses a 1080x1920 canvas; no recommendation is written'),
       zones=['linkedin-vertical-video-9x16'], constraints=['Vertical down to 1:2.4 is accepted'], **LI_VIDEO)
preset('linkedin-banner-profile', 'LinkedIn personal profile banner', 'linkedin', 'banner-profile', 'image', '4:1', ['banner de linkedin', 'portada de linkedin', 'linkedin banner', 'linkedin cover'],
       status='partially_verified', rec=D(1584, 396, 'C', 'answer/a568217'), formats=F(['jpg', 'png'], 'R', 'answer/a549049', 'no GIF'), size=SIZE(8, 'R', 'answer/a549049'),
       constraints=['The display varies with browser and screen', 'No official safe-zone figures are published'])
preset('linkedin-banner-company', 'LinkedIn company Page banner', 'linkedin', 'banner-company', 'image', '189:32', ['banner de empresa de linkedin', 'portada de pagina de empresa de linkedin', 'linkedin company banner'],
       status='partially_verified', rec=D(1512, 256, 'C', 'answer/a570368', 'official size, 5.906:1'), minimum=D(1512, 256, 'C', 'answer/a570368'),
       formats=F(['png', 'jpeg'], 'R', 'answer/a570368'), size=SIZE(3, 'R', 'answer/a570368'),
       constraints=['Official guidance is qualitative: avoid the edges, especially the bottom-right corner; centre key content'])
# ---- Pinterest
preset('pinterest-pin-image', 'Pinterest image Pin', 'pinterest', 'pin-image', 'image', '2:3', ['pin de pinterest', 'pinterest pin', 'pin de imagen'],
       rec=D(1000, 1500, 'C', 'pinterest-product-specs'), formats=F(['bmp', 'jpeg', 'png', 'tiff', 'webp'], 'S', 'review-pin-specs'),
       size=SIZE(20, 'R', 'review-pin-specs', 'web 20 MB; apps 1 GB recommended'),
       constraints=['Pins taller than 2:3 may be cropped in the feed', 'Pinterest converts uploads to 8-bit RGB JPEG; PNG sRGB recommended', 'A faint overlay is applied to near-white and near-black backgrounds (review-pin-specs)'])
preset('pinterest-pin-video', 'Pinterest video Pin', 'pinterest', 'pin-video', 'video', '9:16', ['pin de video', 'pinterest video'],
       rec=D(1080, 1920, 'C', 'review-pin-specs', 'full-screen 9:16; other ratios 1:2, 2:3, 3:4, 4:5, 1:1'), formats=F(['mp4', 'm4v', 'mov'], 'S', 'review-pin-specs', 'web MP4/M4V; Android and iOS also MOV'),
       duration=DUR(4, 300, 'R', 'review-pin-specs'), zones=['pinterest-pin-fullscreen-9x16'], constraints=['H.264 or H.265', 'No organic fps, resolution limits or file size are published'])
# ---- Reddit
preset('reddit-post', 'Reddit post (image or video)', 'reddit', 'post', 'image', '1:1', ['post de reddit', 'reddit post', 'publicacion de reddit'], status='unverified',
       rec=D(1080, 1080, 'T', '360060422572', 'no organic specification was found on official pages'), zones=[MARGIN],
       constraints=['Organic post formats, size, duration and resolution are not documented on the pages consulted', 'Comment videos: 2 s to 3 min, under 1 GB (official, but not a post)'])
preset('reddit-ad-image', 'Reddit ad image', 'reddit', 'ad-image', 'image', '4:5', ['anuncio de imagen de reddit', 'reddit ad image'], context='ad',
       rec=D(1080, 1350, 'C', 'reddit-image-ad-specs'),
       alts=[D(1080, 1080, 'C', 'reddit-image-ad-specs', ratio='1:1'), D(1920, 1080, 'C', 'reddit-image-ad-specs', ratio='16:9'), D(1440, 1080, 'C', 'reddit-image-ad-specs', ratio='4:3')],
       formats=F(['jpg', 'png', 'gif'], 'S', 'reddit-image-ad-specs', 'GIF is shown static'), size=SIZE(3, 'R', 'reddit-image-ad-specs'),
       constraints=['ADVERTISING spec; not an organic post requirement'])
preset('reddit-ad-video', 'Reddit ad video', 'reddit', 'ad-video', 'video', '16:9', ['anuncio de video de reddit', 'reddit ad video'], context='ad',
       rec=D(1920, 1080, 'C', 'business.reddithelp.com/s/article/video-ad-specifications'),
       alts=[D(1440, 1080, 'C', 'business.reddithelp.com/s/article/video-ad-specifications', ratio='4:3')],
       formats=F(['mp4', 'mov'], 'R', 'business.reddithelp.com/articles/Knowledge/video-ad-specifications', 'ProRes not supported'),
       duration=DUR(2, 900, 'R', 'business.reddithelp.com/articles/Knowledge/video-ad-specifications', 'recommended 5-30 s'), fps=FPS(None, {'max': 30}, 'R', 'business.reddithelp.com/articles/Knowledge/video-ad-specifications'),
       size=SIZE(1024, 'R', 'business.reddithelp.com/articles/Knowledge/video-ad-specifications'), constraints=['ADVERTISING spec; not an organic post requirement'])
# ---- X
preset('x-post-image', 'X post with image', 'x', 'post-image', 'image', '16:9', ['post de x', 'publicacion de x', 'tuit con imagen', 'x image post'], status='partially_verified',
       rec=D(1600, 900, 'T', 'quickstart/best-practices', 'X publishes no recommended ratio or pixel size for images'), formats=F(['jpg', 'png', 'gif', 'webp'], 'S', 'quickstart/best-practices'),
       size=SIZE(5, 'R', 'quickstart/best-practices'), zones=[MARGIN], constraints=['Up to 4 photos, 1 GIF or 1 video per post'])
preset('x-post-video', 'X post with video', 'x', 'post-video', 'video', '16:9', ['video de x', 'tuit con video', 'x video'],
       rec=D(1280, 720, 'C', 'quickstart/best-practices'),
       alts=[D(720, 1280, 'C', 'quickstart/best-practices', ratio='9:16'), D(720, 720, 'C', 'quickstart/best-practices', ratio='1:1')],
       minimum=D(32, 32, 'R', 'quickstart/best-practices'), maximum=D(1280, 1024, 'R', 'quickstart/best-practices'),
       formats=F(['mp4'], 'S', 'quickstart/best-practices', 'H.264 High; the page does not enumerate containers'),
       duration=DUR(0.5, 1200, 'R', 'quickstart/best-practices', 'default accounts 20 min; Premium/verified 125 min'),
       fps=FPS(30, {'max': 60}, 'R', 'quickstart/best-practices', '30 or 60 fps recommended; 60 fps maximum'), size=SIZE(8192, 'R', 'quickstart/best-practices', 'default accounts 8 GB; Premium 16 GB'),
       zones=[MARGIN], constraints=['Accepted aspect ratio 1:3 to 3:1; 16:9 or 1:1 recommended', 'YUV 4:2:0 required', 'Audio AAC LC'])
preset('x-post-gif', 'X post with animated GIF', 'x', 'post-gif', 'animation', '16:9', ['gif de x', 'x gif', 'tuit con gif'], status='partially_verified',
       rec=D(1280, 720, 'T', 'quickstart/best-practices', 'documented maximum is 1280x1080'), maximum=D(1280, 1080, 'C', 'quickstart/best-practices'),
       formats=F(['gif'], 'S', 'quickstart/best-practices'), size=SIZE(15, 'R', 'quickstart/best-practices'),
       constraints=['At most 350 frames and 300 million pixels (recommended)'])
# ---- WhatsApp / Snapchat
preset('whatsapp-status', 'WhatsApp Status', 'whatsapp', 'status', 'video', '9:16', ['estado de whatsapp', 'whatsapp status', 'estado whatsapp'], status='unverified',
       rec=D(1080, 1920, 'T', 'faq.whatsapp.com', 'no official specification was found'), zones=[VERT],
       constraints=['Duration, formats, size, ratio and resolution of Status are not documented on the pages found; third-party blogs were not used'])
preset('snapchat-story', 'Snapchat Snap / Story', 'snapchat', 'story', 'video', '9:16', ['historia de snapchat', 'snapchat story', 'story de snapchat', 'snap de snapchat'],
       status='partially_verified', rec=D(1080, 1920, 'T', 'ProfileAssetManagement', 'no organic recommended resolution; the web uploader needs 9:16 at 540x960 or more'),
       minimum=D(540, 960, 'R', '7012310003348', 'web uploader'), formats=F(['mp4'], 'R', '7012310003348'),
       duration=DUR(5, 300, 'R', 'ProfileAssetManagement', 'web uploader 5-60 s; API 5-300 s'), size=SIZE(1024, 'S', 'ProfileAssetManagement', 'API 1 GB'),
       zones=[VERT, 'snap-ads-9x16'], constraints=['9:16 is required when a link or captions are used (API)'])
preset('snapchat-spotlight', 'Snapchat Spotlight', 'snapchat', 'spotlight', 'video', '9:16', ['spotlight', 'snapchat spotlight'], status='partially_verified',
       rec=D(1080, 1920, 'T', 'ProfileAssetManagement', 'no organic recommended resolution'), minimum=D(540, 960, 'R', '7012310003348', 'web uploader'),
       formats=F(['mp4'], 'R', 'ProfileAssetManagement'), duration=DUR(5, 300, 'R', 'ProfileAssetManagement'), size=SIZE(1024, 'S', 'ProfileAssetManagement', 'API 1 GB'),
       zones=[VERT, 'snap-ads-9x16'], constraints=['Description up to 160 characters (API)'])
# ---- Professional destinations
PPT = 'change-the-size-of-your-powerpoint-slides'
preset('presentation-16x9', 'Presentation 16:9', 'presentations', 'slide-16x9', 'document', '16:9', ['presentacion', 'presentacion 16:9', 'diapositiva', 'powerpoint', 'slides'], status='partially_verified',
       rec=D(1920, 1080, 'T', PPT, 'pixel size chosen by TrazoStudio; Microsoft states inches'), zones=[MARGIN],
       physical={'width_in': 13.333, 'height_in': 7.5, 'class': CLS['S'], 'source': sid(PPT), 'note': 'PowerPoint Widescreen default; On-screen Show 16:9 is 10 x 5.625 in'},
       constraints=['Google Slides offers Standard (4:3), Widescreen (16:9), Widescreen (16:10) and Custom; its pixel sizes were not verified', 'PowerPoint custom sizes range from 1 to 56 in'])
preset('presentation-4x3', 'Presentation 4:3', 'presentations', 'slide-4x3', 'document', '4:3', ['presentacion 4:3', 'presentacion estandar', 'diapositiva 4:3'], status='partially_verified',
       rec=D(1440, 1080, 'T', PPT, 'pixel size chosen by TrazoStudio; Microsoft states inches'), zones=[MARGIN],
       physical={'width_in': 10, 'height_in': 7.5, 'class': CLS['S'], 'source': sid(PPT), 'note': 'PowerPoint Standard (4:3)'})
preset('whiteboard-animation', 'Whiteboard animation', 'whiteboard', 'animation', 'video', '16:9', ['whiteboard', 'pizarra animada', 'animacion de pizarra', 'whiteboard animation', 'videoscribe'], status='unverified', context='any',
       rec=D(1920, 1080, 'T', 'trazo', 'internal preset; no external specification was researched for a specific tool'), formats=F(['mp4', 'gif', 'svg'], 'T', 'trazo'), zones=[MARGIN],
       constraints=['Internal TrazoStudio preset; VideoScribe import and animation remain unverified'])
preset('svg-illustration', 'SVG illustration', 'file-format', 'svg', 'vector', '1:1', ['svg', 'ilustracion svg', 'ilustracion vectorial'], context='any', status='partially_verified',
       rec=D(1200, 1200, 'T', 'trazo', 'nominal viewBox; SVG is resolution independent'), formats=F(['svg'], 'S', 'TR/SVG11'),
       constraints=['W3C SVG 1.1 (Second Edition) and the SVG 2 candidate recommendation are the normative references', 'Final resolution does not apply to a vector file'])
preset('png-image', 'PNG image', 'file-format', 'png', 'image', '1:1', ['png', 'imagen png'], context='any', status='partially_verified',
       rec=D(1200, 1200, 'T', 'trazo', 'matches the formatos-boceto arithmetic example'), formats=F(['png'], 'S', 'TR/png-3'),
       constraints=['W3C PNG Third Edition is the normative reference'])
preset('gif-animation', 'GIF animation', 'file-format', 'gif', 'animation', '1:1', ['gif', 'animacion gif', 'gif animado'], context='any', status='partially_verified',
       rec=D(480, 480, 'T', 'trazo', 'chosen to match the exporter 480 px option'), maximum=D(65535, 65535, 'R', 'spec-gif89a.txt', 'derived from the unsigned 16-bit width/height fields'),
       formats=F(['gif'], 'S', 'spec-gif89a.txt'), fps=FPS(10, {'min': 1, 'max': 20}, 'T', 'trazo', 'TrazoStudio exporter: fixed 10 fps in the UI, 1-20 accepted by the server'),
       constraints=['GIF89a allows at most 256 colours per colour table'])
preset('generic-vertical', 'Vertical for mobile (9:16)', 'generic', 'vertical', 'any', '9:16', ['vertical', 'vertical para movil', 'formato vertical', 'para movil', 'para celular', 'mobile vertical'], context='any',
       status='internal', rec=D(1080, 1920, 'T', 'trazo', 'generic TrazoStudio preset'), zones=[VERT], constraints=['Not tied to a platform'])
preset('generic-square', 'Square (1:1)', 'generic', 'square', 'any', '1:1', ['cuadrado', 'formato cuadrado', 'en formato cuadrado', 'square', 'cuadrada'], context='any',
       status='internal', rec=D(1080, 1080, 'T', 'trazo', 'generic TrazoStudio preset'), zones=[MARGIN], constraints=['Not tied to a platform'])
preset('generic-horizontal', 'Horizontal (16:9)', 'generic', 'horizontal', 'any', '16:9', ['horizontal', 'formato horizontal', 'panoramico', 'landscape', 'widescreen'], context='any',
       status='internal', rec=D(1920, 1080, 'T', 'trazo', 'generic TrazoStudio preset'), zones=[MARGIN], constraints=['Not tied to a platform'])
# Platform-independent video resolutions: a resolution word alone never implies a platform.
for gid, label, w, h, aliases, family in (
        ('generic-video-hd', 'Video HD 720p (16:9, any platform)', 1280, 720, ['hd', 'video hd', '720p', 'hd horizontal', 'hd 720p'], 'hd'),
        ('generic-video-fullhd', 'Video Full HD 1080p (16:9, any platform)', 1920, 1080,
         ['full hd', 'fullhd', 'fhd', '1080p', 'hd completo', 'video full hd', 'mp4 full hd'], 'fullhd'),
        ('generic-video-qhd', 'Video QHD 1440p (16:9, any platform)', 2560, 1440, ['qhd', '2k', '1440p', 'video qhd'], 'qhd'),
        ('generic-video-4k', 'Video 4K UHD 2160p (16:9, any platform)', 3840, 2160, ['4k', 'uhd', '2160p', 'ultra hd', 'video 4k'], '4k')):
    preset(gid, label, 'generic', f'video-{family}', 'video', '16:9', aliases, context='any', status='internal', family=family,
           rec=D(w, h, 'T', 'trazo', 'conventional 16:9 size for this resolution name; not re-verified against a standard in this operation'),
           zones=[MARGIN], constraints=['Not tied to a platform: no platform rule is applied unless a platform is named',
                                        'An orientation word (vertical) swaps width and height'])

# Aliases that several presets share; the resolver narrows them by platform or falls back to the default.
AMBIGUOUS = [
    {'alias': 'reel', 'candidates': ['instagram-reels', 'facebook-reels'], 'default': 'instagram-reels'},
    {'alias': 'reels', 'candidates': ['instagram-reels', 'facebook-reels'], 'default': 'instagram-reels'},
    {'alias': 'story', 'candidates': ['instagram-stories', 'facebook-stories', 'snapchat-story'], 'default': 'instagram-stories'},
    {'alias': 'stories', 'candidates': ['instagram-stories', 'facebook-stories'], 'default': 'instagram-stories'},
    {'alias': 'historia', 'candidates': ['instagram-stories', 'facebook-stories', 'snapchat-story'], 'default': 'instagram-stories'},
    {'alias': 'historias', 'candidates': ['instagram-stories', 'facebook-stories'], 'default': 'instagram-stories'},
    {'alias': 'feed', 'candidates': ['instagram-feed-square', 'instagram-feed-portrait', 'facebook-feed'], 'default': 'instagram-feed-portrait'},
    {'alias': 'banner', 'candidates': ['youtube-channel-banner', 'linkedin-banner-profile', 'linkedin-banner-company'], 'default': 'youtube-channel-banner'},
    {'alias': 'portada', 'candidates': ['facebook-cover', 'tiktok-cover', 'linkedin-banner-profile'], 'default': 'facebook-cover'},
    {'alias': 'cover', 'candidates': ['facebook-cover', 'tiktok-cover', 'linkedin-banner-profile'], 'default': 'facebook-cover'},
    {'alias': 'miniatura', 'candidates': ['youtube-thumbnail', 'vimeo-thumbnail'], 'default': 'youtube-thumbnail'},
]
catalog = {
    'schema_version': '1.0', 'catalog_version': CATALOG_VERSION, 'verified_through': VERIFIED,
    'description': 'Publication-format presets for TrazoStudio. Data only: update this file and platform-sources.json without touching SKILL.md.',
    'fact_classes': {
        'official_required': 'Hard requirement or limit stated by the platform or a standard',
        'official_supported': 'Format, ratio or value the platform states it accepts',
        'official_recommended': 'Resolution or setting the platform recommends',
        'trazo_preset': 'TrazoStudio recommendation; not a platform rule',
        'user_preference': 'Set at request time by the user; never stored in the catalog',
        'unverified': 'No official source was found or the value is not confirmed'},
    'verification_statuses': {'verified': 'all key fields have official sources',
                              'partially_verified': 'some key fields are TrazoStudio presets or unverified',
                              'unverified': 'organic specification not found on official pages',
                              'internal': 'TrazoStudio preset, no external specification'},
    'production_defaults': {'video': {'duration_s': 12, 'fps': 30, 'class': 'trazo_preset',
                                      'note': '12 s matches the organizador-estudio default; fps is requested from the exporter, not guaranteed'},
                            'animation': {'duration_s': 12, 'fps': 10, 'class': 'trazo_preset'}},
    'platforms': PLATFORMS, 'ambiguous_aliases': AMBIGUOUS,
    'safe_zone_library': {z['id']: z for z in ZONES}, 'presets': PRESETS}

archive_hashes = {Path(p).name: hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in sorted(glob.glob(str(RAW / '*.json')))}
sources = {'schema_version': '1.0', 'catalog_version': CATALOG_VERSION, 'accessed': VERIFIED,
           'note': 'Claims and quotes are copied from the archived research (research-raw); agent_class is the classification given by the researcher.',
           'research_archive_sha256': archive_hashes,
           'sources': [dict(e, accessed=VERIFIED) for e in sorted(SOURCES.values(), key=lambda s: s['id'])]
           + [{'id': 'trazo-internal', 'kind': 'internal', 'publisher': 'TrazoStudio', 'url': None, 'accessed': VERIFIED, 'claims': [],
               'note': 'Marker for TrazoStudio recommendations and presets'}]}
OUT.mkdir(parents=True, exist_ok=True)
(OUT / 'publication-presets.json').write_text(json.dumps(catalog, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
(OUT / 'platform-sources.json').write_text(json.dumps(sources, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
print(len(PRESETS), 'presets;', len(SOURCES), 'sources;', len(ZONES), 'zones')
