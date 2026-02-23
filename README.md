# 📥 محمّل فيديوهات يوتيوب - YouTube Downloader

تطبيق ويب لتحميل فيديوهات يوتيوب باستخدام Flask و yt-dlp

## 🚀 المميزات

- ✅ واجهة مستخدم جميلة وسهلة الاستخدام
- ✅ تتبع مباشر لتقدم التحميل
- ✅ عداد للوقت المتبقي
- ✅ دعم أفضل جودة (mp4)
- ✅ رسائل feedback واضحة
- ✅ تصميم متجاوب يعمل على جميع الأجهزة

## 📦 التثبيت

### 1. تثبيت المتطلبات

```bash
pip install -r requirements.txt
```

أو يدوياً:

```bash
pip install Flask flask-cors yt-dlp
```

### 2. تشغيل السيرفر

```bash
python app.py
```

السيرفر سيعمل على: `http://localhost:5000`

### 3. فتح الفرونت إند

افتح ملف `download-page.html` في المتصفح

## 🔧 API Endpoints

### 1. بدء التحميل
```
POST /api/download
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID"
}

Response:
{
  "success": true,
  "download_id": "uuid-here",
  "message": "بدأ التحميل بنجاح"
}
```

### 2. متابعة التقدم
```
GET /api/progress/<download_id>

Response:
{
  "status": "downloading",
  "percentage": 45,
  "downloaded": 5242880,
  "total": 11534336,
  "speed": 1048576,
  "eta": 6,
  "filename": "video.mp4"
}
```

### 3. تحميل الملف المكتمل
```
GET /api/download-file/<download_id>
```

### 4. حذف الملفات القديمة
```
POST /api/cleanup
```

### 5. فحص السيرفر
```
GET /health
```

## 📁 هيكل المشروع

```
.
├── app.py                  # الباك إند (Flask)
├── download-page.html      # الفرونت إند
├── requirements.txt        # المتطلبات
├── downloads/             # مجلد الملفات المحملة (يُنشأ تلقائياً)
└── README.md
```

## ⚙️ الإعدادات

### تغيير المنفذ (Port)

في ملف `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5000)  # غيّر 5000 إلى المنفذ المطلوب
```

### تغيير عنوان API في الفرونت إند

في ملف `download-page.html`:
```javascript
const API_URL = 'http://localhost:5000';  // غيّر هذا حسب عنوان السيرفر
```

## 🛠️ التخصيص

### تغيير صيغة التحميل

في ملف `app.py`، داخل دالة `download_video_thread`:

```python
ydl_opts = {
    'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
    # للصوت فقط:
    # 'format': 'bestaudio/best',
    
    # لجودة محددة:
    # 'format': 'bestvideo[height<=720]+bestaudio/best[height<=720]',
}
```

### تغيير مكان حفظ الملفات

```python
DOWNLOAD_FOLDER = 'downloads'  # غيّر اسم المجلد هنا
```

## 🐛 حل المشاكل

### خطأ CORS
تأكد من تثبيت `flask-cors`:
```bash
pip install flask-cors
```

### الفرونت إند لا يتصل بالباك إند
- تأكد من تشغيل السيرفر
- تحقق من عنوان `API_URL` في الفرونت إند
- تأكد من عدم حجب المنفذ من الجدار الناري

### خطأ في التحميل
- تحقق من صحة رابط اليوتيوب
- تأكد من تثبيت `yt-dlp` بشكل صحيح
- قد تحتاج لتحديث `yt-dlp`:
  ```bash
  pip install --upgrade yt-dlp
  ```

## 📝 ملاحظات

- الملفات تُحفظ في مجلد `downloads/`
- يُنصح بحذف الملفات القديمة دورياً باستخدام endpoint `/api/cleanup`
- التطبيق يدعم تحميل فيديو واحد في المرة الواحدة لكل مستخدم

## 🔒 الأمان

⚠️ **تحذير:** هذا التطبيق للاستخدام الشخصي فقط!

للاستخدام العام:
- أضف حد للحجم الأقصى للملفات
- أضف Rate Limiting
- أضف مصادقة للمستخدمين
- احذف الملفات القديمة تلقائياً

## 📄 الترخيص

هذا المشروع مفتوح المصدر للاستخدام الشخصي

## 🤝 المساهمة

مرحباً بالمساهمات! لا تتردد في فتح Issue أو Pull Request

---

صُنع بـ ❤️ لتسهيل تحميل فيديوهات يوتيوب
