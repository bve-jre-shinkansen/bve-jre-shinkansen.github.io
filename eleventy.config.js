import { HtmlBasePlugin } from "@11ty/eleventy";
import fs from "node:fs";

/**
 * BVE JRE Shinkansen Project — site build
 *
 * PATH_PREFIX  : GitHub Pages のサブディレクトリ（例 "/repo-name/"）。
 *                独自ドメインに移行したら "/" にする。未指定なら "/"（ルート配信）。
 */
export default function (eleventyConfig) {
  eleventyConfig.addPlugin(HtmlBasePlugin);

  eleventyConfig.addPassthroughCopy({ "src/assets": "assets" });
  eleventyConfig.addPassthroughCopy({ "src/static": "/" });

  // 言語の切り替え先 URL（/ja/... <-> /en/...）
  eleventyConfig.addFilter("altLang", (url, to) =>
    url.replace(/^\/(ja|en)\//, `/${to}/`)
  );
  // 2026-12-24 -> 2026.12.24
  eleventyConfig.addFilter("dotDate", (s) => (s ? String(s).replaceAll("-", ".") : ""));
  // 日付の表記（言語別）
  eleventyConfig.addFilter("longDate", (s, lang) => {
    if (!s) return "";
    const [y, m, d] = String(s).split("-").map(Number);
    if (lang === "en") {
      const mon = ["January","February","March","April","May","June","July","August","September","October","November","December"][m - 1];
      return `${d} ${mon} ${y}`;
    }
    return `${y}年${m}月${d}日`;
  });
  // 言語別の値を取り出す: {ja:"…", en:"…"} | "…"
  eleventyConfig.addFilter("t", (v, lang) =>
    v && typeof v === "object" && !Array.isArray(v) ? (v[lang] ?? v.ja) : v
  );
  eleventyConfig.addFilter("find", (arr, key, val) => (arr || []).find((x) => x[key] === val));

  // 縦断面図（src/_data/profile.json から SVG を生成）。profile(lang) で呼ぶ。
  eleventyConfig.addShortcode("profile", function (lang) {
    const P = JSON.parse(fs.readFileSync("src/_data/profile.json", "utf8"));
    const S = JSON.parse(fs.readFileSync("src/_data/stations.json", "utf8")).nagano;
    const o = P.origin, end = 237340, kmMax = (end - o) / 1000;
    const W = 1200, L = 56, R = 16, top = 34, H1 = 190, gap = 34, H2 = 86;
    const x = (d) => L + ((d - o) / (end - o)) * (W - L - R);
    const zMax = 900, y = (z) => top + H1 - (z / zMax) * H1;
    const gy0 = top + H1 + gap + H2 / 2, gy = (g) => gy0 - (g / 30) * (H2 / 2);
    const smp = P.samples.filter((s) => s[0] >= o);
    const f = (n) => n.toFixed(1);
    const line = smp.map((s, i) => (i ? "L" : "M") + f(x(s[0])) + " " + f(y(s[1]))).join("");
    const area = line + `L${f(x(end))} ${f(y(0))}L${f(x(o))} ${f(y(0))}Z`;
    // steep (>=25‰) parts of the elevation line
    let steep = "";
    for (const [a, b, g] of P.segments) {
      if (Math.abs(g) < 25 || b < o) continue;
      const part = smp.filter((s) => s[0] >= a && s[0] <= b);
      if (part.length > 1) steep += part.map((s, i) => (i ? "L" : "M") + f(x(s[0])) + " " + f(y(s[1]))).join("");
    }
    // gradient step area
    let gl = `M${f(x(o))} ${f(gy(0))}`;
    for (const s of smp) gl += `L${f(x(s[0]))} ${f(gy(s[2]))}`;
    gl += `L${f(x(end))} ${f(gy(0))}Z`;
    let gsteep = "";
    for (const [a, b, g] of P.segments) {
      if (Math.abs(g) < 25 || b < o) continue;
      const a2 = Math.max(a, o);
      gsteep += `<rect x="${f(x(a2))}" y="${f(Math.min(gy(g), gy(0)))}" width="${f(Math.max(1, x(b) - x(a2)))}" height="${f(Math.abs(gy(g) - gy(0)))}"/>`;
    }
    const ja = lang === "ja";
    // summit (highest point) with estimated absolute elevation
    const top1 = smp.reduce((a, b) => (b[1] > a[1] ? b : a));
    const sx = x(top1[0]), sy = y(top1[1]);
    const elev = Math.round(top1[1] + (P.railAnchor || 0));
    const label = ja ? "最高地点　標高 約" + elev + " m" : "Summit, approx. " + elev + " m";
    const lw = ja ? 13 * label.length : 8.7 * label.length;
    const summit = `<g class="pf-summit"><line x1="${f(sx)}" x2="${f(sx + 14)}" y1="${f(sy)}" y2="${f(sy + 22)}"/><rect x="${f(sx + 10)}" y="${f(sy + 22)}" width="${f(lw + 16)}" height="24"/><text x="${f(sx + 18)}" y="${f(sy + 39)}">${label}</text><circle cx="${f(sx)}" cy="${f(sy)}" r="5"/></g>`;
    let grid = "";
    for (const z of [0, 200, 400, 600, 800]) grid += `<line class="pf-grid" x1="${L}" x2="${W - R}" y1="${f(y(z))}" y2="${f(y(z))}"/><text class="pf-tick" x="${L - 8}" y="${f(y(z)) + 4}" text-anchor="end">${z}</text>`;
    for (const g of [30, 0, -30]) grid += `<line class="pf-grid${g === 0 ? " pf-zero" : ""}" x1="${L}" x2="${W - R}" y1="${f(gy(g))}" y2="${f(gy(g))}"/><text class="pf-tick" x="${L - 8}" y="${f(gy(g)) + 4}" text-anchor="end">${g > 0 ? "+" : ""}${g}</text>`;
    let st = "";
    S.filter((s) => !s.depot).forEach((s, i, a) => {
      const X = x(o + s.km * 1000);
      const anchor = i === 0 ? "start" : i === a.length - 1 ? "end" : "middle";
      st += `<line class="pf-st" x1="${f(X)}" x2="${f(X)}" y1="${top - 6}" y2="${gy0 + H2 / 2}"/><text class="pf-stn" x="${f(X)}" y="${top - 12}" text-anchor="${anchor}">${ja ? s.ja : s.en}</text>`;
    });
    const t = ja
      ? { a1: "高崎からの高低差（m）", a2: "勾配（‰）", cap: "本データの線形（工事誌等に基づく）から計算した縦断面図。高低差は高崎を0 mとした相対値。赤は25‰以上の区間。最高地点の標高は、国土地理院の標高データとの照合から推定したレール面の値。", title: "高崎～長野新幹線車両センターの縦断面図" }
      : { a1: "Height above Takasaki (m)", a2: "Gradient (‰)", cap: "Vertical profile calculated from this route data’s alignment (based on construction records). Heights are relative to Takasaki (0 m). Red marks gradients of 25‰ or more. The summit elevation is an estimate for rail level, based on comparison with GSI elevation data.", title: "Vertical profile, Takasaki – Nagano Shinkansen Depot" };
    const data = JSON.stringify(smp.map((s) => [+((s[0] - o) / 1000).toFixed(1), Math.round(s[1]), s[2]]));
    return `<figure class="pf" data-profile>
<svg viewBox="0 0 ${W} ${top + H1 + gap + H2 + 26}" role="img" aria-label="${t.title}">
<title>${t.title}</title>
${grid}
<path class="pf-area" d="${area}"/><path class="pf-line" d="${line}"/><path class="pf-steep" d="${steep}"/>
${summit}
<path class="pf-garea" d="${gl}"/><g class="pf-gsteep">${gsteep}</g>
${st}
<text class="pf-ax" x="${L}" y="${top + H1 + 18}">${t.a1}</text>
<text class="pf-ax" x="${L}" y="${gy0 + H2 / 2 + 20}">${t.a2}</text>
<text class="pf-ax" x="${W - R}" y="${gy0 + H2 / 2 + 20}" text-anchor="end">${ja ? "高崎起点" : "From Takasaki"} ${kmMax.toFixed(1)} km</text>
<g class="pf-hover" hidden><line class="pf-cross" y1="${top - 6}" y2="${gy0 + H2 / 2}"/><circle class="pf-dot" r="5"/></g>
</svg>
<p class="pf-tip" hidden></p>
<figcaption>${t.cap}</figcaption>
<script type="application/json" class="pf-data">${data}</script>
<script type="application/json" class="pf-geo">${JSON.stringify({ L, R, W, top, H1, zMax, kmMax, lang })}</script>
</figure>`;
  });

  return {
    dir: { input: "src", includes: "_includes", data: "_data", output: "_site" },
    pathPrefix: process.env.PATH_PREFIX || "/",
    templateFormats: ["njk", "md", "html"],
    htmlTemplateEngine: "njk",
    markdownTemplateEngine: "njk",
  };
}
