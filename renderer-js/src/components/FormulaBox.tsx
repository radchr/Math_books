import React, { useMemo } from "react";
import katex from "katex";
import "katex/dist/katex.min.css";

interface FormulaBoxProps {
  latex: string;
  fontSize?: number;
  color?: string;
}

export const FormulaBox: React.FC<FormulaBoxProps> = ({
  latex,
  fontSize = 44,
  color = "#FACC15",
}) => {
  const html = useMemo(() => {
    if (!latex.trim()) return "";
    return katex.renderToString(latex, {
      displayMode: true,
      throwOnError: false,
      strict: false,
    });
  }, [latex]);

  if (!html) return null;

  return (
    <div
      style={{
        background: "rgba(15, 23, 42, 0.85)",
        border: "2px solid rgba(56, 189, 248, 0.45)",
        borderRadius: 20,
        padding: "24px 32px",
        color,
        fontSize,
        textAlign: "center",
        boxShadow: "0 16px 40px rgba(0,0,0,0.4)",
      }}
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
};
