#!/usr/bin/env python3
"""Create a captioned, illustrated Hindi dinosaur-science Short."""

from __future__ import annotations

import argparse
import json
import random
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

IST = ZoneInfo("Asia/Kolkata")
WIDTH, HEIGHT = 1080, 1920
VOICE = "hi-IN-SwaraNeural"
MIN_DURATION_SECONDS = 45.0
MAX_DURATION_SECONDS = 60.0
TARGET_SECONDS = 53.0
MIN_RAW_DURATION_SECONDS = 37.0
MAX_RAW_DURATION_SECONDS = 67.0
MIN_TEMPO = 0.82
MAX_TEMPO = 1.12
FONT_PATH = "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf"
PALETTES = [
    ((9, 20, 43), (24, 63, 84), (117, 230, 190)),
    ((28, 16, 48), (73, 38, 91), (255, 190, 95)),
    ((8, 36, 47), (28, 89, 84), (133, 222, 232)),
    ((41, 22, 30), (99, 48, 47), (252, 132, 108)),
]


@dataclass(frozen=True)
class Episode:
    title: str
    beats: tuple[str, ...]

    @property
    def narration(self) -> str:
        return " ".join(self.all_beats)

    @property
    def all_beats(self) -> tuple[str, ...]:
        return (
            "नमस्कार! आज एक डायनासोर विज्ञान के सवाल को जीवाश्मों के सबूत से समझते हैं।",
            *self.beats,
            "याद रखिए, विज्ञान नए सबूतों के साथ बदलता है। ऐसी ही और हिंदी विज्ञान कहानियों के लिए जुड़े रहिए।",
        )


EPISODES = (
    Episode(
        "टी-रेक्स की काट",
        (
            "टी-रेक्स के दाँत सिर्फ डरावने नहीं थे—वे उसके खाने के तरीके के सुराग भी हैं।",
            "कुछ दाँत केले जितने लंबे थे और पीछे की ओर मुड़े रहते थे, ताकि शिकार फिसलकर बाहर न निकले।",
            "उनके मोटे, मज़बूत आकार से पता चलता है कि वे हड्डी तक कुचल सकते थे।",
            "वैज्ञानिक दाँतों के घिसाव और जीवाश्म मल को देखकर उसके भोजन के संकेत खोजते हैं।",
            "लेकिन हर टी-रेक्स एक जैसा नहीं खाता था। अगली बार किसी जीवाश्म को देखो, उसमें छिपी कहानी सोचो।",
        ),
    ),
    Episode(
        "डायनासोर के पंख",
        (
            "कुछ डायनासोर के पंख थे—और यह बात जीवाश्मों से पता चली, कल्पना से नहीं।",
            "चीन में मिले कई छोटे थेरोपोड जीवाश्मों में पंखों की छाप सुरक्षित मिली है।",
            "शुरुआत में पंख शायद उड़ने के लिए नहीं, बल्कि गर्मी बचाने या दिखावे के काम आते थे।",
            "आज के पक्षी थेरोपोड डायनासोरों के जीवित वंशज हैं, इसलिए पक्षी भी डायनासोर परिवार का हिस्सा हैं।",
            "हर डायनासोर पंखदार नहीं था। विज्ञान में एक जीवाश्म पूरी पुरानी तस्वीर बदल सकता है।",
        ),
    ),
    Episode(
        "डायनासोर के अंडे",
        (
            "डायनासोर के बच्चे दुनिया में कैसे आते थे? जवाब है—अंडों से, और कुछ घोंसले आज भी मिले हैं।",
            "जीवाश्म घोंसलों में अंडों की कतारें दिखाती हैं कि कुछ प्रजातियाँ समूह में घोंसले बनाती थीं।",
            "एक घोंसले में मिले बच्चे यह संकेत दे सकते हैं कि माता-पिता उनकी देखभाल करते थे।",
            "अंडों का आकार और खोल प्रजाति के अनुसार बदलता था; हर अंडा विशाल नहीं होता था।",
            "नर्म मिट्टी और समय ने ये निशान बचाए। एक छोटा अंडा भी बड़े वैज्ञानिक सवालों का जवाब देता है।",
        ),
    ),
    Episode(
        "अंतरिक्ष से आया बदलाव",
        (
            "लगभग छह करोड़ छियासठ लाख साल पहले, पृथ्वी पर एक बड़ा बदलाव हुआ।",
            "मेक्सिको के युकातान इलाके में विशाल क्षुद्रग्रह टकराया और चिक्शुलूब नाम का गड्ढा बना।",
            "धूल और मलबे ने सूरज की रोशनी घटाई, जिससे भोजन-श्रृंखलाएँ बुरी तरह प्रभावित हुईं।",
            "गैर-पक्षी डायनासोर विलुप्त हुए, लेकिन पक्षियों के पूर्वजों में से कुछ बच निकले।",
            "ज्वालामुखी और जलवायु भी उस दौर में बदल रहे थे। यह एक घटना नहीं, कठिन बदलावों की कहानी है।",
        ),
    ),
    Episode(
        "विशाल सॉरोपोड",
        (
            "कुछ डायनासोर इतने विशाल कैसे हुए? लंबे सॉरोपोड इसका शानदार उदाहरण हैं।",
            "उनकी लंबी गर्दन ऊँचे पेड़ों तक पहुँचने में मदद कर सकती थी, हालाँकि वैज्ञानिक भोजन के तरीके पर चर्चा करते हैं।",
            "खोखली हड्डियाँ, हवा से जुड़े थैले और बड़े शरीर को सहारा देने वाले पैर उनके आकार में मददगार थे।",
            "वे हाथी जैसे नहीं चलते थे; उनका शरीर, चाल और साँस लेने का ढंग अलग था।",
            "हर सॉरोपोड एक ही आकार का नहीं था। जीवाश्म हमें बताते हैं कि विशालता के कई रास्ते थे।",
        ),
    ),
    Episode(
        "क्या डायनासोर दहाड़ते थे?",
        (
            "फिल्मों की टी-रेक्स दहाड़ सुनकर लगता है कि वैज्ञानिक उसकी आवाज़ जानते हैं। सच इतना आसान नहीं।",
            "आवाज़ बनाने वाले कोमल अंग आम तौर पर जीवाश्म नहीं बनते, इसलिए असली आवाज़ रिकॉर्ड नहीं हुई।",
            "कुछ डायनासोर के सिर की बनावट और आधुनिक पक्षियों से तुलना, संभावित आवाज़ों के सुराग देती है।",
            "पक्षी चहचहाते हैं और मगरमच्छ गहरी ध्वनि निकालते हैं; दोनों डायनासोरों के जीवित रिश्तेदार हैं।",
            "इसलिए टी-रेक्स की आवाज़ कल्पना हो सकती है। जीवाश्म हमें हड्डियाँ बताते हैं, साउंडट्रैक नहीं।",
        ),
    ),
    Episode(
        "क्या सभी डायनासोर विशाल थे?",
        (
            "डायनासोर सुनते ही विशालकाय जीव याद आते हैं, लेकिन कई डायनासोर इंसान से छोटे थे।",
            "कुछ छोटे थेरोपोड मुर्गे जितने थे और तेज़ी से दौड़ सकते थे।",
            "छोटे शरीर को जीवाश्म रिकॉर्ड में पहचानना कठिन है, इसलिए उनके अवशेष कम मिल सकते हैं।",
            "पक्षी आज भी छोटे आकार के डायनासोरों की विविधता दिखाते हैं।",
            "डायनासोरों का आकार बहुत अलग-अलग था। अगली बार किसी दैत्य की तस्वीर देखो, उसके छोटे रिश्तेदार भी याद रखना।",
        ),
    ),
    Episode(
        "डायनासोर के रंग",
        (
            "क्या वैज्ञानिक जानते हैं कि डायनासोर किस रंग के थे? कभी-कभी, उनके पंखों के जीवाश्म मदद करते हैं।",
            "कुछ जीवाश्मों में मेलानोसोम नाम के सूक्ष्म ढाँचे सुरक्षित मिले हैं, जो आज के पंखों में भी पाए जाते हैं।",
            "उनके आकार की तुलना आधुनिक पक्षियों से करके वैज्ञानिक संभावित रंगों का अनुमान लगाते हैं।",
            "एक छोटे पंखदार डायनासोर सिनोसॉरोप्टेरिक्स की पूँछ पर गहरे और हल्के छल्लों के संकेत मिले।",
            "रंगों का अनुमान हर जीवाश्म में संभव नहीं। जहाँ सबूत कम हों, विज्ञान साफ़ कहता है—हमें अभी नहीं पता।",
        ),
    ),
    Episode(
        "जीवाश्म कैसे बनते हैं?",
        (
            "डायनासोर की हड्डी लाखों साल कैसे बचती है? सही हालात में वह जीवाश्म बन सकती है।",
            "मृत शरीर जल्दी मिट्टी या रेत में दब जाए, तो सड़ने और बिखरने से कुछ हिस्सा बच सकता है।",
            "भूजल के खनिज हड्डी के खाली हिस्सों में भरते हैं और समय के साथ उसे पत्थर जैसा बना देते हैं।",
            "फिर हवा, पानी और खुदाई उसे दोबारा सतह पर ला सकते हैं।",
            "हर हड्डी जीवाश्म नहीं बनती। इसलिए वैज्ञानिक हर खोज को संभालकर दर्ज करते हैं—यह पृथ्वी का पुराना रिकॉर्ड है।",
        ),
    ),
    Episode(
        "डायनासोर कैसे सोते थे?",
        (
            "क्या डायनासोर खड़े-खड़े सोते थे? जीवाश्म हमें कुछ सुराग देते हैं, लेकिन पूरी नींद नहीं दिखाते।",
            "कुछ छोटे थेरोपोड के जीवाश्म मुड़ी हुई मुद्रा में मिले हैं, जैसे आज के सोते पक्षी।",
            "इससे पता चलता है कि कुछ डायनासोर शायद सिर को शरीर के पास रखकर आराम करते थे।",
            "लेकिन एक मुद्रा से हर प्रजाति की नींद का नियम नहीं बनाया जा सकता।",
            "जीवाश्म एक पल को पत्थर में रोकते हैं। वैज्ञानिक उस पल को आज के जानवरों से मिलाकर समझते हैं।",
        ),
    ),
    Episode(
        "क्या टी-रेक्स तेज़ दौड़ता था?",
        (
            "फिल्मों में टी-रेक्स कारों के पीछे दौड़ता है, लेकिन असली चाल पर वैज्ञानिक सावधानी से सोचते हैं।",
            "उसकी भारी देह और पैरों की हड्डियाँ बताती हैं कि बहुत तेज़ दौड़ने से चोट लग सकती थी।",
            "कंप्यूटर मॉडल और जीवाश्मों के आधार पर उसकी संभावित रफ्तार के अलग-अलग अनुमान हैं।",
            "कुछ शोध उसे तेज़ चलने वाला, पर तेज़ दौड़ में सीमित मानते हैं।",
            "सटीक गति तय करना कठिन है। विज्ञान में मॉडल अनुमान देते हैं, पत्थर पर लिखी गारंटी नहीं।",
        ),
    ),
    Episode(
        "डायनासोर के रिश्तेदार",
        (
            "डायनासोर आज भी हमारे आसपास हैं—उनके जीवित वंशज पक्षियों को ध्यान से देखो।",
            "जीवाश्मों में पंख, हड्डियों की बनावट और घोंसलों के सुराग पक्षियों को थेरोपोडों से जोड़ते हैं।",
            "इसलिए कबूतर, कौआ और मुर्गी, वैज्ञानिक वर्गीकरण में जीवित डायनासोर हैं।",
            "मगरमच्छ डायनासोर नहीं, पर उनके और पक्षियों के साझा पुराने रिश्तेदार थे।",
            "अगली बार किसी चिड़िया को उड़ते देखो, याद रखना—डायनासोरों की कहानी पूरी तरह खत्म नहीं हुई।",
        ),
    ),
)


def episode_for_day(day: date) -> Episode:
    """Choose one of the prepared, fact-checked episodes deterministically."""
    return EPISODES[day.toordinal() % len(EPISODES)]


def check_duration(duration: float) -> None:
    if not MIN_DURATION_SECONDS <= duration <= MAX_DURATION_SECONDS:
        raise ValueError(
            f"Generated video is {duration:.1f}s; YouTube Shorts narration must be "
            f"{MIN_DURATION_SECONDS:.0f}-{MAX_DURATION_SECONDS:.0f}s. "
            "Adjust the selected Hindi script or voice rate."
        )


def audio_tempo(raw_duration: float) -> float:
    if not MIN_RAW_DURATION_SECONDS <= raw_duration <= MAX_RAW_DURATION_SECONDS:
        raise ValueError(
            f"Raw Hindi narration is {raw_duration:.1f}s; expected "
            f"{MIN_RAW_DURATION_SECONDS:.0f}-{MAX_RAW_DURATION_SECONDS:.0f}s. "
            "Adjust the selected Hindi script."
        )
    return min(MAX_TEMPO, max(MIN_TEMPO, raw_duration / TARGET_SECONDS))


def run(command: list[str]) -> None:
    subprocess.run(command, check=True, text=True)


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "json",
            str(path),
        ],
        check=True,
        text=True,
        capture_output=True,
    )
    return float(json.loads(result.stdout)["format"]["duration"])


def get_font(size: int) -> ImageFont.FreeTypeFont:
    if not Path(FONT_PATH).is_file():
        raise FileNotFoundError(
            f"Hindi font not found at {FONT_PATH}; install fonts-noto-core."
        )
    return ImageFont.truetype(FONT_PATH, size=size)


def wrapped_lines(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    width: int,
) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and draw.textlength(candidate, font=font) > width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def draw_dinosaur(
    draw: ImageDraw.ImageDraw, accent: tuple[int, int, int], variant: int
) -> None:
    base = (9, 19, 30)
    offset = variant * 12
    # A hand-drawn, generic theropod silhouette keeps the artwork original.
    draw.ellipse((300 + offset, 740, 800 + offset, 1060), fill=base)
    draw.polygon(
        [(360 + offset, 900), (110 + offset, 1040), (65 + offset, 1020),
         (300 + offset, 825)],
        fill=base,
    )
    draw.polygon(
        [(670 + offset, 840), (760 + offset, 600), (840 + offset, 580),
         (825 + offset, 890)],
        fill=base,
    )
    draw.ellipse((760 + offset, 535, 935 + offset, 680), fill=base)
    draw.polygon(
        [(900 + offset, 600), (1000 + offset, 630), (915 + offset, 660)],
        fill=base,
    )
    draw.polygon(
        [(410 + offset, 990), (390 + offset, 1230), (340 + offset, 1230),
         (330 + offset, 1020)],
        fill=base,
    )
    draw.polygon(
        [(675 + offset, 985), (720 + offset, 1210), (665 + offset, 1230),
         (590 + offset, 1010)],
        fill=base,
    )
    draw.polygon(
        [(595 + offset, 880), (690 + offset, 940), (620 + offset, 960),
         (550 + offset, 920)],
        fill=base,
    )
    draw.ellipse((895 + offset, 570, 915 + offset, 590), fill=accent)
    draw.line((170, 1270, 930, 1270), fill=accent, width=5)


def create_scene(
    path: Path, episode: Episode, beat_index: int, beat_count: int, seed: int
) -> None:
    top, bottom, accent = PALETTES[(seed + beat_index) % len(PALETTES)]
    image = Image.new("RGB", (WIDTH, HEIGHT))
    gradient = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        blend = y / (HEIGHT - 1)
        color = tuple(int(top[i] * (1 - blend) + bottom[i] * blend) for i in range(3))
        gradient.line((0, y, WIDTH, y), fill=color)

    draw = ImageDraw.Draw(image, "RGBA")
    rng = random.Random(seed * 100 + beat_index)
    for _ in range(75):
        x = rng.randrange(WIDTH)
        y = rng.randrange(100, 1450)
        radius = rng.choice((2, 3, 4))
        draw.ellipse((x - radius, y - radius, x + radius, y + radius), fill=(*accent, 130))

    draw.rounded_rectangle((70, 95, 1010, 255), radius=42, fill=(5, 14, 28, 175))
    draw.text((120, 128), f"दैनिक डायनासोर विज्ञान  •  {beat_index + 1}/{beat_count}",
              font=get_font(48), fill=(245, 248, 255))
    title_lines = wrapped_lines(draw, episode.title, get_font(76), 850)
    for line_number, line in enumerate(title_lines[:2]):
        draw.text((120, 300 + line_number * 100), line, font=get_font(76),
                  fill=(*accent, 255), stroke_width=2, stroke_fill=(5, 14, 28))
    draw_dinosaur(draw, accent, beat_index % 3)
    draw.text((120, 1370), "जीवाश्मों से मिली कहानी", font=get_font(46),
              fill=(240, 244, 250))
    draw.rounded_rectangle((70, 1465, 1010, 1480), radius=8, fill=(*accent, 210))
    image.save(path, format="PNG", optimize=True)


def write_captions(path: Path, beats: tuple[str, ...], duration: float) -> None:
    weights = [max(1, len(beat.replace(" ", ""))) for beat in beats]
    total_weight = sum(weights)
    start = 0.15
    entries: list[str] = []
    for index, (beat, weight) in enumerate(zip(beats, weights), start=1):
        end = duration - 0.1 if index == len(beats) else start + duration * weight / total_weight
        entries.extend(
            [
                str(index),
                f"{format_srt_time(start)} --> {format_srt_time(end)}",
                "\n".join(wrapped_lines_for_srt(beat, 42)),
                "",
            ]
        )
        start = end
    path.write_text("\n".join(entries), encoding="utf-8")


def wrapped_lines_for_srt(text: str, max_chars: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if current and len(candidate) > max_chars:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines


def format_srt_time(seconds: float) -> str:
    milliseconds = round(seconds * 1000)
    hours, remainder = divmod(milliseconds, 3_600_000)
    minutes, remainder = divmod(remainder, 60_000)
    whole_seconds, milliseconds = divmod(remainder, 1000)
    return f"{hours:02}:{minutes:02}:{whole_seconds:02},{milliseconds:03}"


def make_video(episode: Episode, day: date, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="dinosaur-short-") as temp_name:
        temp = Path(temp_name)
        narration_path = temp / "narration.mp3"
        subprocess.run(
            [
                sys.executable,
                "-m",
                "edge_tts",
                "--voice",
                VOICE,
                "--text",
                episode.narration,
                "--write-media",
                str(narration_path),
            ],
            check=True,
        )
        raw_duration = probe_duration(narration_path)
        tempo = audio_tempo(raw_duration)
        audio_duration = raw_duration / tempo

        captions = temp / "captions.srt"
        write_captions(captions, episode.all_beats, audio_duration)
        concat_file = temp / "scenes.txt"
        scene_weight = [max(1, len(beat.replace(" ", ""))) for beat in episode.all_beats]
        with concat_file.open("w", encoding="utf-8") as manifest:
            for index, weight in enumerate(scene_weight):
                image_path = temp / f"scene-{index}.png"
                create_scene(image_path, episode, index, len(scene_weight), day.toordinal())
                manifest.write(f"file '{image_path.as_posix()}'\n")
                manifest.write(f"duration {audio_duration * weight / sum(scene_weight):.3f}\n")
            manifest.write(f"file '{(temp / f'scene-{len(scene_weight) - 1}.png').as_posix()}'\n")

        output_path = output_dir / f"dinosaur-science-hi-{day.isoformat()}.mp4"
        subtitle_filter = (
            f"subtitles=filename='{captions.as_posix()}':"
            "force_style='FontName=Noto Sans Devanagari,FontSize=23,"
            "PrimaryColour=&H00FFFFFF,OutlineColour=&H00101420,"
            "BorderStyle=1,Outline=3,Shadow=0,Alignment=2,MarginV=250'"
        )
        run(
            [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_file),
                "-i",
                str(narration_path),
                "-vf",
                f"fps=30,scale={WIDTH}:{HEIGHT},setsar=1,{subtitle_filter}",
                "-map",
                "0:v:0",
                "-map",
                "1:a:0",
                "-t",
                f"{audio_duration:.3f}",
                "-filter:a",
                f"atempo={tempo:.4f}",
                "-c:v",
                "libx264",
                "-preset",
                "veryfast",
                "-crf",
                "23",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-b:a",
                "128k",
                "-movflags",
                "+faststart",
                str(output_path),
            ]
        )

    final_duration = probe_duration(output_path)
    check_duration(final_duration)
    metadata_path = output_path.with_suffix(".json")
    metadata_path.write_text(
        json.dumps(
            {
                "date": day.isoformat(),
                "title": f"डायनासोर विज्ञान: {episode.title} #Shorts",
                "duration_seconds": round(final_duration, 2),
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"Created {output_path} ({final_duration:.1f}s; voice={VOICE})")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("artifacts"))
    parser.add_argument("--date", help="IST date in YYYY-MM-DD format (for local previews)")
    args = parser.parse_args()
    day = date.fromisoformat(args.date) if args.date else datetime.now(IST).date()
    episode = episode_for_day(day)
    print(f"Generating {day.isoformat()}: {episode.title}")
    make_video(episode, day, args.output)


if __name__ == "__main__":
    main()
