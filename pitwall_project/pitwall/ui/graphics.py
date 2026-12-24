from html import escape
from pitwall.ui.car_images import PHOTO_CARS, TEAM_CAR_DATA
from pitwall.ui.track_images import REAL_TRACKS


def team_car_svg(color, label, number):
    if label in PHOTO_CARS:
        return f'<img class="team-car-photo" src="{PHOTO_CARS[label]}" alt="{escape(label)} Formula 1 car side profile" loading="lazy">'
    primary, accent = TEAM_CAR_DATA.get(label, (color, '#FFFFFF'))
    safe_label = escape(label)
    return f'''<svg class="team-car-svg" viewBox="0 0 360 120" role="img" aria-label="{safe_label} Formula 1 car"><g stroke="#0d1013" stroke-width="4" stroke-linejoin="round"><circle cx="76" cy="94" r="18" fill="#15181c"/><circle cx="76" cy="94" r="8" fill="#9da3a6"/><circle cx="286" cy="94" r="18" fill="#15181c"/><circle cx="286" cy="94" r="8" fill="#9da3a6"/><path d="M25 88h42l20-25 66-8 31-25h43l32 25 72 16 26 17h-36l-8-13H77l-10 13H25Z" fill="{primary}"/><path d="M150 55l27-29h38l24 29-22 7h-50Z" fill="{accent}"/><path d="M171 35h35l-8 15h-36Z" fill="#182027"/><path d="M35 78h65l-13 12H25Z" fill="{accent}"/><path d="M286 76h49l15 14h-58Z" fill="{accent}"/></g><text x="178" y="88" text-anchor="middle" fill="#fff" font-size="16" font-family="monospace" font-weight="700">{number}</text></svg>'''


def trophy_svg(kind):
    label = 'DRIVERS' if kind == 'drivers' else 'CONSTRUCTORS'
    return '<svg class="trophy" viewBox="0 0 80 90" role="img" aria-label="' + label + ' championship trophy"><path d="M24 9h32v14c0 17-7 27-16 30-9-3-16-13-16-30Z" fill="currentColor"/><path d="M24 16H9c0 18 8 28 21 30M56 16h15c0 18-8 28-21 30" fill="none" stroke="currentColor" stroke-width="5"/><path d="M40 53v18M23 79h34" stroke="currentColor" stroke-width="6"/></svg>'


def track_svg(track_key):
    src = REAL_TRACKS.get(track_key, REAL_TRACKS["albert"])
    return f'<img class="track-image" src="{src}" alt="{escape(track_key)} real circuit layout" loading="lazy">'
