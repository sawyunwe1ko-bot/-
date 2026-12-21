ZERØX KARAOKE AI

ဒီ project မှာ Demucs AI (htdemucs) ကိုသုံးပြီး မူရင်းသီချင်းကို
Instrumental (no_vocals) နဲ့ Vocals အဖြစ် ခွဲပေးပါတယ်။

LOCAL TEST:
1) Python 3.10-3.12 အသုံးပြုရန် အကြံပြုသည်။
2) pip install -r requirements.txt
3) uvicorn server:app --host 0.0.0.0 --port 8000
4) Browser မှ http://127.0.0.1:8000 ကိုဖွင့်ပါ။

RENDER:
- Render မှာ Python Web Service အသစ်တစ်ခုဖန်တီးပြီး ဒီ project ကို GitHub သို့တင်ပါ။
- Build: pip install -r requirements.txt
- Start: uvicorn server:app --host 0.0.0.0 --port $PORT
- AI model ပထမဆုံးအကြိမ် download လုပ်ရပြီး disk/RAM/CPU အများကြီးလိုနိုင်သည်။
- Render Free instance သည် RAM/disk/processing ကန့်သတ်ချက်ကြောင့် မလုံလောက်နိုင်ပါ။
- ပထမ request တွင် model download ကြောင့် ကြာနိုင်သည်။ Production အတွက် persistent disk နှင့် RAM လုံလောက်သော paid instance လိုနိုင်သည်။

SECURITY / LIMITATIONS:
- ဒီ demo က login မပါသေးပါ။ Public deployment တွင် upload size limit, authentication,
  rate limiting, job cleanup, persistent storage တို့ ထပ်ထည့်သင့်သည်။
- Audio separation သည် AI ခန့်မှန်းမှုဖြစ်၍ vocal အနည်းငယ်ကျန်နိုင်သည်။
