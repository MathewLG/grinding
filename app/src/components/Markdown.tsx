import { marked } from "marked";
import { useMemo } from "react";
import { cx } from "./ui";

marked.setOptions({ gfm: true, breaks: false });

/** Renders our own, trusted, build-time content. */
export function Markdown({ text, className }: { text: string; className?: string }) {
  const html = useMemo(() => marked.parse(text ?? "", { async: false }) as string, [text]);
  return <div className={cx("prose", className)} dangerouslySetInnerHTML={{ __html: html }} />;
}

export function InlineMarkdown({ text }: { text: string }) {
  const html = useMemo(() => marked.parseInline(text ?? "", { async: false }) as string, [text]);
  return <span dangerouslySetInnerHTML={{ __html: html }} />;
}
