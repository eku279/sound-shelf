# Sound shelf · Полиця звуків

[English](#english) · [Українська](#українська)

## English

165 short sounds of 72 kinds for Bible videos: pages, doors, footsteps, water, wind, animals, tools, bells and soft whooshes. All trimmed and brought to an even loudness.

**[Listen to them](https://eku279.github.io/sound-shelf/)**

- **What you may do:** 137 sounds are CC0 or in the public domain, so use them anywhere without credit. 24 are CC BY 4.0 and need one credit line. 4 (the donkey and the sling) were made with Google Gemini: no credit is needed, but Google’s terms don’t allow using them to develop AI models. [CREDITS.md](CREDITS.md) lists them all and has that line. The code and texts are under the [MIT License](LICENSE).
- **What isn't here:** sirens, alarms, explosions, gunfire and thunder. Many people who see these videos live with air raids.
- **Who made it:** AI (Claude) chose, trimmed and measured the sounds for the videos of Edison Wu in Odesa, Ukraine. He approved the collection as a whole, not sound by sound. In `shelf.json`, `status` shows what the picker gives out: `yes` (in use), `no` (taken off) or `waiting` (new, or a weak match in a computer check, so a person should listen first).

### For scripts

```sh
git clone --depth 1 https://github.com/eku279/sound-shelf
cd sound-shelf
python3 tools/shelf.py list
python3 tools/shelf.py pick page-turn:3 thud --series topic-film
```

`pick` returns the files as JSON. Each day a series starts with the next take, so its videos on two days in a row don't open with the same sound. `hit` is the second at which the sound is loudest: put that on the cut. Only sounds with the status `yes` are given out; `--waiting` adds the ones that still wait for a listener. Sounds that need a credit line come only with `--credit`.

One-time sounds are levelled to about −20 LUFS (their loudest tenth of a second) and loops to about −28 LUFS. A few very short or sharp ones stay lower, so that no peak goes above −3 dBFS. Set the level in your own mix.

To change the shelf, edit `shelf.json`, then run `python3 tools/credits.py` and `python3 tools/check.py`.

## Українська

165 коротких звуків для біблійних відео, 72 види: сторінки, двері, кроки, вода, вітер, тварини, знаряддя, дзвони й м’який шум повітря. Усі обрізані й вирівняні за гучністю.

**[Послухати](https://eku279.github.io/sound-shelf/)**

- **Що можна робити:** 137 звуків мають ліцензію CC0 або є суспільним надбанням, тож їх можна використовувати будь-де без згадки автора. Ще 24 мають ліцензію CC BY 4.0, і для них в описі відео потрібен рядок з автором, джерелом, ліцензією та змінами. Ще 4 звуки (осел і праща) створив Google Gemini: автора вказувати не треба, але умови Google не дозволяють розробляти на них моделі ШІ. Готовий рядок і весь список є в [CREDITS.md](CREDITS.md). Код і тексти мають [ліцензію MIT](LICENSE).
- **Чого тут немає:** сирен, тривог, вибухів, пострілів і грому. Багато глядачів живуть під повітряними тривогами.
- **Хто це зробив:** штучний інтелект (Claude) вибрав, обрізав і виміряв ці звуки для відео Едісона Ву з Одеси. Він схвалив збірку загалом, а не кожен звук окремо. У файлі `shelf.json` поле `status` показує, які звуки видає скрипт: `yes` (у користуванні), `no` (вилучено) або `waiting` (новий звук або комп’ютерна перевірка не впевнена, тож спершу має послухати людина).

More free pages · Інші безкоштовні сторінки: [eku279.github.io](https://eku279.github.io/)
