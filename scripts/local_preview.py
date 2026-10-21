"""Local thumbnails and optional pairing cards. No network or generation calls."""
import hashlib
import io
import json
from pathlib import Path


def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024), b''): h.update(chunk)
    return h.hexdigest()


def make_previews(paths, outdir, width=320, title=None, font_path=None):
    from PIL import Image, ImageDraw, ImageFont, ImageOps
    if type(width) is not int or not 64 <= width <= 2048:
        raise ValueError('缩略图宽度须为64–2048像素')
    sources = [Path(p).resolve() for p in paths]
    if not sources or len(set(sources)) != len(sources):
        raise ValueError('请提供不重复的封面文件')
    outdir = Path(outdir).resolve()
    font = None
    if title is not None:
        if not isinstance(title, str) or not title.strip() or len(title) > 500:
            raise ValueError('组合预览标题须为1–500字')
        choices = [font_path] if font_path else [
            'C:/Windows/Fonts/msyh.ttc', '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
            '/System/Library/Fonts/PingFang.ttc']
        found = next((p for p in choices if p and Path(p).is_file()), None)
        if not found:
            raise ValueError('组合卡片需要可用中文字体；请用--font指定本地合法字体')
        font = ImageFont.truetype(str(found), max(14, round(width * .05)))
    outputs, assets = {}, []
    for source in sources:
        source_sha = sha(source)
        with Image.open(source) as im:
            if im.format not in ('PNG', 'JPEG', 'WEBP'):
                raise ValueError('只支持PNG/JPEG/WebP')
            im.verify()
        with Image.open(source) as im:
            if im.width * im.height > 50_000_000: raise ValueError('图片像素过大')
            im.load()
            picture = ImageOps.exif_transpose(im).convert('RGB')
        w = min(width, picture.width)
        thumb = picture.resize((w, max(1, round(picture.height * w / picture.width))), Image.Resampling.LANCZOS)
        name = source.stem + '_' + source_sha[:10] + '_small.png'
        target = outdir / name
        buf = io.BytesIO(); thumb.save(buf, format='PNG'); outputs[target] = buf.getvalue()
        item = {'source': str(source), 'source_sha256': source_sha, 'source_size': list(picture.size),
                'thumbnail': str(target), 'size': list(thumb.size)}
        if title is not None:
            pad = 14; card_w = max(width, 240)
            d = ImageDraw.Draw(Image.new('RGB', (1, 1)))
            lines, line = [], ''
            for char in title:
                if char == '\n':
                    lines.append(line); line = ''; continue
                if line and d.textbbox((0, 0), line + char, font=font)[2] > card_w - 2 * pad:
                    lines.append(line); line = char
                else:
                    line += char
            if line: lines.append(line)
            line_h = round(font.size * 1.6)
            card = Image.new('RGB', (card_w, thumb.height + len(lines) * line_h + 4 * pad + line_h), 'white')
            card.paste(thumb, ((card_w-thumb.width)//2, pad))
            draw = ImageDraw.Draw(card)
            for i, line in enumerate(lines):
                draw.text((pad, thumb.height + 2*pad + i*line_h), line, font=font, fill='#151515')
            draw.text((pad, card.height-line_h-pad), '编辑示意 · 非平台界面', font=font, fill='#666666')
            target = outdir / (source.stem + '_' + source_sha[:10] + '_pair.png')
            buf = io.BytesIO(); card.save(buf, format='PNG'); outputs[target] = buf.getvalue()
            item['pair_preview'] = str(target)
        assets.append(item)
    manifest = {'local_only': True, 'imagegen_calls': 0, 'assets': assets,
                'notice': '等比例缩略图；组合卡片仅为编辑示意；不代表真实观众测试'}
    outputs[outdir/'manifest.json'] = (json.dumps(manifest, ensure_ascii=False, indent=2)+'\n').encode('utf-8')
    # Preflight every output so a bad input/collision does not leave half a result.
    for target, data in outputs.items():
        if target.resolve() in sources:
            raise ValueError('拒绝覆盖输入文件')
        if target.exists() and (not target.is_file() or target.read_bytes() != data):
            raise ValueError('输出已存在且内容不同，请使用新的预览目录: '+str(target))
    outdir.mkdir(parents=True, exist_ok=True)
    created = []
    try:
        for target, data in outputs.items():
            if not target.exists():
                with target.open('xb') as stream: stream.write(data)
                created.append(target)
    except Exception:
        for target in created: target.unlink(missing_ok=True)
        raise
    return manifest
