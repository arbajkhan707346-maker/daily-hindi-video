# Daily Hindi Dinosaur Science Shorts

यह repository हर दिन भारत समय शाम 7 बजे एक 9:16 हिंदी Dinosaur Science वीडियो बनाती है और YouTube Data API से अपलोड करती है। वीडियो में मूल vector illustrations, Hindi voice narration और Hindi captions होते हैं; FFmpeg इसे MP4 में render करता है। वीडियो की अवधि 45–60 सेकंड के बाहर होने पर workflow अपलोड करने के बजाय fail होगा।

## GitHub Actions setup

### 1. YouTube API और OAuth credentials तैयार करें

1. [Google Cloud Console](https://console.cloud.google.com/) में project बनाएँ और **YouTube Data API v3** enable करें।
2. OAuth consent screen configure करें. Authorization के लिए अपना Google/YouTube channel account test user के रूप में जोड़ें।
3. **OAuth client ID → Desktop app** बनाएँ और JSON अपने computer पर सुरक्षित रखें। उसे checkout के बाहर रखा जा सकता है।
4. Repository की root directory में dependencies install करके OAuth helper को उस JSON का path दें:

   ```bash
   python -m pip install -r requirements.txt
   python scripts/create_youtube_token.py --credentials /safe/path/credentials.json
   ```

   Browser में उसी YouTube channel से sign in करके access दें। Helper repository root में `token.json` बनाएगा। इसमें refresh token और client secret होते हैं—इसे कभी commit या share न करें।
5. Repository के **Settings → Secrets and variables → Actions → New repository secret** में `token.json` की इन तीन values को अलग-अलग secrets बनाएँ:

   | Secret name | `token.json` key |
   | --- | --- |
   | `YOUTUBE_CLIENT_ID` | `client_id` |
   | `YOUTUBE_CLIENT_SECRET` | `client_secret` |
   | `YOUTUBE_REFRESH_TOKEN` | `refresh_token` |

`credentials.json` और `token.json` `.gitignore` में शामिल हैं, लेकिन फिर भी इन्हें GitHub पर न डालें। OAuth consent screen अगर **Testing** में रहे, तो Google refresh token सात दिन में expire हो सकता है। नियमित चलाने के लिए consent screen को **In production** में ले जाएँ। YouTube API के नए/असत्यापित projects से uploads private तक सीमित हो सकते हैं; सार्वजनिक uploads के लिए Google की API verification requirements पूरी करें।

### 2. Upload visibility चुनें

Workflow में **Settings → Secrets and variables → Actions → Variables** के अंतर्गत `YOUTUBE_PRIVACY_STATUS` नाम का repository variable जोड़ें:

- `private` — default; पहले परीक्षण के लिए अनुशंसित।
- `unlisted` — link वाला कोई भी व्यक्ति देख सकता है।
- `public` — video सार्वजनिक रूप से publish होगा।

Variable न होने पर uploader `private` इस्तेमाल करता है। Channel और API permissions जाँच लेने के बाद इसे `public` करें यदि हर वीडियो तुरंत प्रकाशित करना है।

### 3. Workflow चलाएँ

- `main` branch पर workflow हर दिन `13:30 UTC` (भारत समय `19:00`) पर चलता है। GitHub scheduled runs में कुछ देरी हो सकती है।
- **Actions → Daily Hindi Dinosaur Short → Run workflow** से manual run करें।
- हर run अपने generated MP4 और metadata को 14 दिनों के लिए artifact के रूप में रखता है। दोबारा manual run करने पर एक नया YouTube upload बन सकता है।

Workflow को repository की Actions settings में enabled होना चाहिए। Repository के Actions secrets सुरक्षित रखें; video render और upload के लिए GitHub-hosted Ubuntu runner, internet access और YouTube API quota आवश्यक हैं।

## स्थानीय preview

Linux पर FFmpeg और Noto Devanagari font install करें; फिर:

```bash
sudo apt-get install ffmpeg fonts-noto-core
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python src/generate_short.py --output artifacts
```

`--date YYYY-MM-DD` देकर IST date के लिए deterministic episode preview कर सकते हैं। स्थानीय generation के लिए YouTube credentials नहीं चाहिए। `artifacts/` में MP4 और JSON metadata बनेंगे। Upload को Actions workflow संभालता है।

## क्या बनता है

- चुने हुए हिंदी script से `hi-IN-SwaraNeural` voice narration और timed Hindi subtitles।
- Pillow से बने original illustrations, FFmpeg से 1080×1920, 30 fps H.264/AAC MP4।
- हर दिन के लिए पूर्व-लिखे विज्ञान-आधारित episode scripts में deterministic rotation।
- YouTube title, Hindi metadata, `#Shorts` और configurable privacy status।

TTS के लिए Edge online service से संपर्क करता है। कोई YouTube credential source code, video या workflow log में नहीं लिखा जाता; सभी OAuth values GitHub Actions secrets से पढ़ी जाती हैं।
