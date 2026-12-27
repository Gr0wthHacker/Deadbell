# Look and feel

The world is a tram depot after the end. Every screen is made of things you could find there: **enamel plates** with brass rims, **printed tickets**, **destination blinds**, chunky levers for buttons, and **pictures of the real 3D things**. It must read as a game at first glance, never as an app settings list.

## Building blocks (src/ui/look.css, pictures in public/assets/ui, painted by tools/ui_art.mjs)
| Use | Class |
| --- | --- |
| Green enamel plate, the normal panel | `.panel`, `.rows`, `.fr-plate`; screwed corners for a screen's main panel `.fr-screws` |
| Dark iron, for quiet info | `.fr-dark` |
| Lit plate, for "yours" or chosen | `.fr-lit` |
| Red plate, for danger, bosses, enemies | `.fr-red` |
| Paper ticket: zones to choose, rewards, contracts, results, anything you take or spend | `.fr-ticket`, `.fr-ticket-gold` for the best one, `.fr-ticket-used` for finished. Text colors flip by themselves |
| Heading | `.top > .grow` is a destination blind |
| The one action that leaves for a run | `.main.go` (red). Other main action `.main` (brass). Second choice `.side` (teal). Never two brass or red buttons side by side |
| Square picture of an item | `.plate.t0`-`.t5` (rim in tier color) holding `pic(name, size)` |
| Meter | `.bar` + `i`, `.b` brass, `.d` red |

`pic(name, w, alt, h)` in src/ui/pics.ts gives a rendered picture (assets/pic/NAME.webp). Line icons from icons.ts only for small marks (arrows, lock, check, health, rule icons).

## Rules
- One clear thing to do on each screen, big, at thumb height. Everything else steps back.
- Pictures first, then a number, then words. No paragraph over two lines. No list row without a picture when a picture exists.
- Numbers that matter are large, in `--cond` (Barlow Condensed 700). Place names and screen titles may use `--head` (Bitter).
- Show change: Power going up counts up, bars fill, new gear lands with a pop. Keep each under 700 ms, off when motion is off (`.still` on the root).
- Text at least 15 px, touch targets at least 48 px, 320 px wide phones and 1.3 text size still work. Wide windows: `.scr` stays 560 px, home at left.
- Plain words, sentence case, no em dashes, no lore, no exclamation marks except none.
- Rare colors keep their meaning: red = danger or go, brass = reward or main action, teal = second choice or safe, cream paper = something you choose or receive.
