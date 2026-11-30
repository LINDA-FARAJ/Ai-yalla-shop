# ربط Node.js مع API إنشاء الإعلان

هذا الدليل يوضح طريقة إنشاء API في Node.js يستقبل طلبات الواجهة الأمامية، ثم يمررها إلى خدمة FastAPI الحالية، ويعيد النتيجة للعميل.

## المتطلبات

- Node.js 20 أو أحدث.
- تشغيل خدمة FastAPI على المنفذ `8000`.
- مفتاح `GROQ_API_KEY` مضبوط في بيئة FastAPI.

## إنشاء مشروع Node.js

```powershell
mkdir advertisement-node-api
cd advertisement-node-api
npm init -y
npm install express multer dotenv
```

أنشئ ملف `.env`:

```dotenv
PORT=3000
ADVERTISEMENT_API_URL=http://127.0.0.1:8000/api/v1/advertisements/generate
IMAGE_API_PUBLIC_URL=http://127.0.0.1:8000
```

`ADVERTISEMENT_API_URL` هو عنوان FastAPI الذي يتصل به خادم Node.js. أما `IMAGE_API_PUBLIC_URL` فيجب أن يكون عنوان خدمة الصور الذي يمكن للعميل الوصول إليه؛ غيّره عند النشر.

## خادم Node.js

احفظ التالي باسم `server.js`:

```js
require("dotenv").config();

const express = require("express");
const multer = require("multer");

const app = express();
const upload = multer({
  storage: multer.memoryStorage(),
  limits: { fileSize: 4 * 1024 * 1024 },
});

const apiUrl = process.env.ADVERTISEMENT_API_URL;
const imageApiPublicUrl = process.env.IMAGE_API_PUBLIC_URL;

if (!apiUrl || !imageApiPublicUrl) {
  throw new Error("Set ADVERTISEMENT_API_URL and IMAGE_API_PUBLIC_URL in .env");
}

app.post(
  "/api/v1/advertisements/generate",
  upload.single("image"),
  async (req, res, next) => {
    try {
      if (!req.file) {
        return res.status(400).json({ detail: "The image field is required." });
      }
      if (!req.body.category || !req.body.category.trim()) {
        return res.status(400).json({ detail: "The category field is required." });
      }

      const form = new FormData();
      form.append(
        "image",
        new Blob([req.file.buffer], {
          type: req.file.mimetype || "application/octet-stream",
        }),
        req.file.originalname
      );

      for (const field of [
        "category",
        "category_description",
        "gender",
        "product_name",
        "product_description",
        "brand_identity",
        "additional_instructions",
        "upscale",
      ]) {
        const defaultValue = field === "brand_identity" ? "{}" : field === "upscale" ? "false" : "";
        form.append(field, req.body[field] ?? defaultValue);
      }

      const upstream = await fetch(apiUrl, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: form,
        signal: AbortSignal.timeout(120000),
      });
      const payload = await upstream.json();

      if (!upstream.ok) {
        return res.status(upstream.status).json(payload);
      }

      if (payload.data?.advertisement_image) {
        payload.data.advertisement_image = new URL(
          payload.data.advertisement_image,
          `${imageApiPublicUrl.replace(/\/+$/, "")}/`
        ).toString();
      }

      return res.status(upstream.status).json(payload);
    } catch (error) {
      return next(error);
    }
  }
);

app.use((error, req, res, next) => {
  if (error instanceof multer.MulterError) {
    const status = error.code === "LIMIT_FILE_SIZE" ? 413 : 400;
    return res.status(status).json({ detail: error.message });
  }

  console.error(error);
  return res.status(502).json({ detail: "Advertisement service is unavailable." });
});

const port = Number(process.env.PORT || 3000);
app.listen(port, () => {
  console.log(`Node.js API listening on http://127.0.0.1:${port}`);
});
```

شغّل الخدمة:

```powershell
node server.js
```

## استدعاء API الخاص بـ Node.js

أرسل طلب `multipart/form-data` إلى:

```text
POST http://127.0.0.1:3000/api/v1/advertisements/generate
```

الحقول المطلوبة والاختيارية:

| الحقل | النوع | ملاحظات |
|---|---|---|
| `image` | ملف | مطلوب؛ صورة المنتج، بحد أقصى 4 MiB |
| `category` | نص | مطلوب |
| `category_description` | نص | اختياري |
| `gender` | نص | اختياري: `male` أو `female` أو `unisex` أو `not_applicable` |
| `product_name` | نص | اختياري |
| `product_description` | نص | اختياري |
| `brand_identity` | نص JSON | اختياري؛ مثال: `{"primary_color":"#111111"}` |
| `additional_instructions` | نص | اختياري |
| `upscale` | نص | اختياري؛ `true` أو `false` |

مثال PowerShell:

```powershell
curl.exe -X POST "http://127.0.0.1:3000/api/v1/advertisements/generate" `
  -F "image=@D:\path\to\product.jpg" `
  -F "category=Women's Clothing" `
  -F "gender=female" `
  -F 'brand_identity={"primary_color":"#111111","preferred_visual_style":"clean premium"}' `
  -F "upscale=false"
```

يرجع Node.js استجابة FastAPI نفسها، مع تحويل `data.advertisement_image` إلى رابط كامل باستخدام `IMAGE_API_PUBLIC_URL`. أخطاء التحقق من البيانات تُعاد برمز HTTP المناسب من الخدمة، وأخطاء الاتصال بخدمة FastAPI تُعاد كـ `502`.
