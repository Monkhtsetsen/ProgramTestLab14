# Ажил 3: Self-healing локатор

- **AI:** Claude Code, загвар Claude Opus 5.5 (`claude-opus-5-5`)
- **Огноо:** 2026-12-16
- **Хэлбэр:** Промптыг Claude Code сессийн дотор агент томьёолж, өөрөө гүйцэтгэсэн. Агент demo-v1.html-ийг мөн харсан байсан.

## Промпт

```text
Playwright тестийн page.locator('#loginBtn').click() эвдэрсэн:
TimeoutError: locator.click: Timeout 10000ms exceeded.

Хуудасны одоогийн DOM:

<!DOCTYPE html>
<html lang="mn">
<head><meta charset="utf-8"><title>Нэвтрэх — v2 (шинэчилсэн дизайн)</title></head>
<body>
  <header><h1>Тавтай морил</h1></header>
  <main>
    <form class="auth-form">
      <div class="field"><input name="user_email" type="email" placeholder="И-мэйл хаяг"></div>
      <div class="field"><input name="user_password" type="password" placeholder="Нууц үг"></div>
      <button class="btn btn-primary" type="submit">Нэвтрэх</button>
    </form>
  </main>
</body>
</html>

Эвдэрсэн #loginBtn локаторын оронд шинэ локатор санал болго,
итгэлцлийн үндэслэлээ тайлбарла.
```

## Хариулт

**Санал болгож буй локатор:** `page.locator('button[type="submit"]')`

**Итгэлцэл: өндөр.** Үндэслэл:

- DOM-д `<button>` ганцхан байгаа тул локатор яг нэг элементэд таарна.
- `type="submit"` нь товчны үүргийг илэрхийлнэ. Дизайн өөрчлөгдөхөд class-аас илүү тогтвортой.
- `loginBtn` гэсэн id нэвтрэх товчийг заана, харин энэ товчны текст «Нэвтрэх».

**Эрсдэл:** хуудсанд хоёр дахь submit товч (жишээ нь хайлт) нэмэгдвэл локатор хоёр элементэд таарч унана. Тиймээс дарахын өмнө товчны текстийг шалгах хэрэгтэй.

**Татгалзсан хувилбарууд:**

| Локатор | Шалтгаан |
|---|---|
| `.btn-primary` | Загварын class. Дизайн солигдоход эвдэрнэ, өөр товчинд ч хэрэглэгдэж болно |
| `form.auth-form > button` | DOM-ын бүтцээс хамаарна. Товчийг `<div>`-д оруулахад эвдэрнэ |

Текст нь тогтвортой бол `getByRole('button', { name: 'Нэвтрэх' })` урт хугацаанд илүү найдвартай.
