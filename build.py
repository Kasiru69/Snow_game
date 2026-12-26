"""Puts game.py inside one HTML file: index.html (standalone) and page.html (for publishing)."""
code = open("game.py", encoding="utf-8").read()
page = '''<title>Barfbaari Gully</title>
<meta name="claude:search" content="A snowball throwing game on a snowy Indian street, written in Python. Swipe to make a snowball, drag to aim at walking people, and they reply with funny Hinglish meme-style lines.">
<link href="https://fonts.googleapis.com/css2?family=Baloo+2:wght@500;800&display=swap" rel="stylesheet">
<style>
:root{color-scheme:dark}
html,body{margin:0;height:100%;overflow:hidden;background:#0b1030;overscroll-behavior:none}
#game{position:fixed;inset:0;width:100%;height:100%;touch-action:none;user-select:none;-webkit-user-select:none;display:block}
#loading{position:fixed;inset:40% 16px auto;text-align:center;color:#fff;font:600 18px sans-serif;pointer-events:none}
</style>
<canvas id="game" aria-label="Snowball street game"></canvas>
<div id="loading">Barf gir rahi hai... loading</div>
<script src="https://cdn.jsdelivr.net/npm/brython@3.13.0/brython.min.js"></script>
<script type="text/python">
''' + code + '''
</script>
<script>
window.addEventListener("load", function () {
  var box = document.getElementById("loading");
  if (window.brython) brython();
  else if (box) box.textContent = "Game load nahi hua. Internet check karke page reload karo.";
});
</script>
'''
open("page.html", "w", encoding="utf-8").write(page)
open("index.html", "w", encoding="utf-8").write(
    '<!doctype html>\n<html lang="hi">\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n' + page)