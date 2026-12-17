import { HtmlBasePlugin } from "@11ty/eleventy";

/**
 * BVE JRE Shinkansen Project — site build
 *
 * PATH_PREFIX  : GitHub Pages のサブディレクトリ（例 "/bve-jre-shinkansen-web/"）。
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

  return {
    dir: { input: "src", includes: "_includes", data: "_data", output: "_site" },
    pathPrefix: process.env.PATH_PREFIX || "/",
    templateFormats: ["njk", "md", "html"],
    htmlTemplateEngine: "njk",
    markdownTemplateEngine: "njk",
  };
}
