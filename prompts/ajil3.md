# Ажил 3 — AI Prompt (self-healing локатор)

- AI: ChatGPT
- Model: GPT-6.2
- Огноо: 2026-12-17

## Prompt

`demo-v2.html`-ийн DOM-ыг өгөөд: хуучин тест `#loginBtn` локатороор товчийг дардаг
байсан ч v2-д id алга болсон. Эвдэрсэн `#loginBtn` локаторын оронд шинэ локатор
санал болго, итгэлцлийн үндэслэлээ тайлбарла.

## DOM (demo-v2.html)

```html
<form class="auth-form">
  <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
  <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
  <button class="btn btn-primary" type="submit">Нэвтрэх</button>
</form>
```

## AI-ийн хариулт

Саналын 1-р эрэмбэ (сонгосон): `page.locator('button[type="submit"]', { hasText: 'Нэвтрэх' })`
- Итгэлцэл: өндөр. `type="submit"` нь товчны функциональ шинж (form-ийг илгээдэг),
  `hasText: 'Нэвтрэх'` нь хэрэглэгчийн харж буй нэр — class (`btn btn-primary`) шиг
  дизайны өөрчлөлтөд эвдрэхгүй. Хоёр шинж хамт байгаа тул бусад товчтой
  мөргөлдөх магадлал бага.

Саналын 2-р эрэмбэ: `page.getByRole('button', { name: 'Нэвтрэх' })`
- Итгэлцэл: хамгийн өндөр (семантик, accessibility tree дээр суурилсан).
  Үүнийг тусдаа «семантик локатор» тестээр туршсан.

Саналын 3-р эрэмбэ (аваагүй): `.auth-form button.btn-primary` — class-д тулгуурласан
тул дараагийн дизайн өөрчлөлтөд дахин эвдрэх эрсдэлтэй.

## Тэмдэглэл

`demo-v2.html`-д id огт байхгүй (`user_email`, `user_password` нь `name`).
Тиймээс self-healing локатор нь v1, v2 хоёуланд ажиллана — гэхдээ энэ нь
тестийг «засаж» байгаа бөгөөд семантик локатор шиг урьдчилан тэсвэртэй биш.
