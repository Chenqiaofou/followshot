"""Quietly, a desktop app that does not exist: drag one slider and the noise is gone."""
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/followshot/scripts'))
from followshot import Film


def film(lang='en'):
    t = (lambda en, zh: zh) if lang == 'zh' else (lambda en, zh: en)
    f = Film('Quietly', t('Take the noise out of any recording.', '把录音里的杂音拿掉。'), accent=('#6A4DF5', '#9C87FF'), logo='wave', lang=lang)

    # The desktop
    desk = f.add(0, 0, 800, 440).mask(16)
    c = f.color
    desk.parts.append(f'<linearGradient id="sky" x2="1" y2="1"><stop stop-color="{c(("#8FA8FF", "#2A2F6B"))}"/><stop offset=".5" stop-color="{c(("#C79BF2", "#5B3A86"))}"/><stop offset="1" stop-color="{c(("#FFB9A8", "#A4557A"))}"/></linearGradient><rect width="800" height="440" fill="url(#sky)"/>')
    desk.parts.append('<path d="M0 320C150 260 280 370 440 325S700 245 800 290V440H0Z" fill="#fff" opacity=".18"/><path d="M0 385C190 340 310 420 480 385S720 340 800 365V440H0Z" fill="#fff" opacity=".16"/>')
    desk.rect(0, 0, 800, 26, 0, '#FFFFFF', extra='opacity=".28"')
    desk.text(16, 18, 'Quietly', 13, 'white', 700)
    desk.text(784, 18, '9:41', 13, 'white', 600, 'right')

    win = desk.window(222, 52, 540, 346, 'interview.wav')
    empty = win.add(20, 62, 500, 264)
    empty.rect(0, 0, 500, 264, 16, 'none', 'faint', 2, 'stroke-dasharray="7 7"')
    empty.app(222, 62, 'download', 56, 'hover', 'sub')
    empty.text(250, 156, t('Drop a recording here', '把录音拖到这里'), 21, weight=600, align='center')
    empty.text(250, 185, t('Any length, any format', '多长都行，什么格式都行'), 16, 'sub', align='center')

    # The recording: speech in colour, noise in grey. The noise shrinks with the slider.
    random.seed(4)
    view = win.add(20, 60, 500, 134)
    view.rect(0, 0, 500, 134, 14, 'side', 'line')
    voice = lambda n: max(0, math.sin(n * .21) * math.sin(n * .043 + .6)) ** .7 if n % 47 < 38 else 0
    noise, speech = view.add(0, 0, 500, 134), view.add(0, 0, 500, 134)
    d1 = d2 = ''
    for n in range(79):
        x, a, b = 16 + n * 6, 12 + random.random() * 22, (voice(n) + .8 * voice(n + 62)) * (42 + random.random() * 16)
        d1 += f'M{x} {67 - a:.0f}V{67 + a:.0f}'
        if b > 4: d2 += f'M{x} {67 - min(b, 57):.0f}V{67 + min(b, 57):.0f}'
    noise.parts.append(f'<path d="{d1}" stroke="{c("sub")}" stroke-width="3" stroke-linecap="round" opacity=".45"/>')
    speech.parts.append(f'<path d="{d2}" stroke="{c("accent")}" stroke-width="3" stroke-linecap="round"/>')
    panel = win.add(20, 204, 500, 124)
    panel.text(2, 26, t('Noise', '杂音'), 18, weight=600)
    amount = panel.count(498, 26, 100, 18, 'sub', 600, 'right', '{:.0f}%')
    slider = panel.slider(0, 50, 500, 1)
    compare = panel.add(0, 80, 220, 38)
    compare.rect(0, 0, 220, 38, 10, 'hover')
    chip = compare.rect(3, 3, 106, 32, 8, ('#FFFFFF', '#5C5C65'), 'line').start(dx=108)
    before, after = compare.add(0, 0, 110, 38), compare.add(110, 0, 110, 38)
    before.text(56, 24.5, t('Before', '处理前'), 16, weight=600, align='center')
    after.text(54, 24.5, t('After', '处理后'), 16, weight=600, align='center')
    save = panel.button(500 - 104, 80, t('Export', '导出'), size=16, w=104, h=38)
    work = (222, 100, 540, 306)

    def wav(name, color):
        k = desk.add(60, 120, 84, 104)
        k.card(14, 0, 56, 68, 9, 'white', ('#E2E2E7', '#E2E2E7'), .6)
        k.icon(27, 18, 'wave', 30, color, thick=1.7)
        k.text(42, 90, name, 14, 'white', 600, 'center')
        return k
    icon = wav('interview.wav', '#6A4DF5')

    f.page(t('Drop it in.', '拖进来。'))
    f.drag(icon, 226, 70, see=(24, 52, 624, 304), at=(.5, .4))
    icon.hide('pop'); empty.hide()
    view.show('rise', delay=.1); panel.show(delay=.2)
    f.wait(1)

    f.page(t('Slide the noise away.', '一拉，杂音就没了。'))
    with f.slide(slider, .06, 1.6, see=work) as together:
        together(noise.pivot(250, 67), tall=.05, opacity=.5)
        amount.run(6, 1.6, how='sine')
    f.wait(1.2)

    f.page(t('Hear the difference.', '听听差别。'))
    head = view.rect(14, 10, 2.5, 114, 1.2, 'ink')
    f.click(before, see=work)
    chip.to(dx=0, time=.22); noise.to(tall=1, opacity=1, time=.3)
    head.show(time=.1).to(dx=468, time=3.6, how='linear')
    f.wait(1)
    f.click(after)
    chip.to(dx=108, time=.22); noise.to(tall=.05, opacity=.5, time=.3)
    f.wait(1.5)
    head.hide()

    f.page(t('Export. Done.', '导出，完事。'))
    f.click(save, see=work)
    desk.notice(784 - 268, 34, t('Saved to your desktop', '存到桌面了'), 'clean.wav', w=268).show('slide', delay=.3)
    wav('clean.wav', '#1F9D57').show('pop', delay=.5)
    f.wait(.35)
    f.look((400, 0, 400, 200), 1.75)
    f.wait(1.9)
    return f


if __name__ == '__main__':
    here = Path(__file__).resolve().parents[1] / 'docs/films'
    film('en').save(here / 'quietly')
    film('zh').save(here / 'quietly-zh')
