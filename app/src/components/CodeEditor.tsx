import { useEffect, useRef } from "react";
import { Compartment, EditorState, StateEffect, StateField, Prec, type Extension } from "@codemirror/state";
import { EditorView, Decoration, keymap, lineNumbers, highlightActiveLine, highlightActiveLineGutter, drawSelection, type DecorationSet } from "@codemirror/view";
import { defaultKeymap, history, historyKeymap, indentWithTab, undo } from "@codemirror/commands";
import { indentOnInput, bracketMatching, indentUnit } from "@codemirror/language";
import { closeBrackets, closeBracketsKeymap, autocompletion } from "@codemirror/autocomplete";
import { python } from "@codemirror/lang-python";
import { oneDark } from "@codemirror/theme-one-dark";

const setErrorLine = StateEffect.define<number | null>();
const errorLineField = StateField.define<DecorationSet>({
  create: () => Decoration.none,
  update(deco, tr) {
    deco = deco.map(tr.changes);
    for (const e of tr.effects) {
      if (e.is(setErrorLine)) {
        if (e.value == null || e.value < 1 || e.value > tr.state.doc.lines) return Decoration.none;
        const line = tr.state.doc.line(e.value);
        return Decoration.set([Decoration.line({ class: "cm-error-line" }).range(line.from)]);
      }
    }
    if (tr.docChanged) return Decoration.none;
    return deco;
  },
  provide: (f) => EditorView.decorations.from(f),
});

const baseTheme = EditorView.theme({
  "&": { backgroundColor: "#0a0e14" },
  ".cm-gutters": { backgroundColor: "#0a0e14", borderRight: "1px solid #1f2630" },
  ".cm-content": { paddingBottom: "40vh" },
});

// Vim keybindings load on demand, so the editor stays small for everyone else.
const loadVim = () => import("@replit/codemirror-vim").then((m) => m.vim());

// On phone-sized screens long lines wrap instead of running off the right edge, where a sideways scroll is easy to miss.
const NARROW = "(max-width: 767px)";
const narrowNow = () => typeof window !== "undefined" && !!window.matchMedia?.(NARROW).matches;

export interface CodeEditorHandle { insert: (text: string) => void; focus: () => void; undo: () => void }

export function CodeEditor({ value, onChange, onRun, onSubmit, errorLine, readOnly, ariaLabel, handleRef, blockPaste, onPasteBlocked, vim }: {
  vim?: boolean;
  value: string;
  onChange?: (v: string) => void;
  onRun?: () => void;
  onSubmit?: () => void;
  errorLine?: number | null;
  readOnly?: boolean;
  ariaLabel?: string;
  handleRef?: (h: CodeEditorHandle | null) => void;
  blockPaste?: boolean;
  onPasteBlocked?: () => void;
}) {
  const host = useRef<HTMLDivElement>(null);
  const view = useRef<EditorView | null>(null);
  const vimSlot = useRef(new Compartment());
  const wrapSlot = useRef(new Compartment());
  const callbacks = useRef({ onChange, onRun, onSubmit, blockPaste, onPasteBlocked });
  callbacks.current = { onChange, onRun, onSubmit, blockPaste, onPasteBlocked };

  useEffect(() => {
    const extensions: Extension[] = [
      vimSlot.current.of([]),
      wrapSlot.current.of(narrowNow() ? EditorView.lineWrapping : []),
      lineNumbers(), highlightActiveLineGutter(), highlightActiveLine(), drawSelection(), history(),
      indentOnInput(), bracketMatching(), closeBrackets(), autocompletion(), indentUnit.of("    "),
      python(), oneDark, baseTheme, errorLineField,
      EditorView.contentAttributes.of({ "aria-label": ariaLabel ?? "Code editor", autocapitalize: "off", autocorrect: "off", spellcheck: "false" }),
      Prec.highest(keymap.of([
        { key: "Mod-Enter", run: () => { callbacks.current.onRun?.(); return true; } },
        { key: "Mod-Shift-Enter", run: () => { callbacks.current.onSubmit?.(); return true; } },
      ])),
      keymap.of([...closeBracketsKeymap, ...defaultKeymap, ...historyKeymap, indentWithTab]),
      EditorView.domEventHandlers({
        paste: () => {
          if (!callbacks.current.blockPaste) return false;
          callbacks.current.onPasteBlocked?.();
          return true;
        },
        drop: () => !!callbacks.current.blockPaste,
      }),
      EditorView.updateListener.of((u) => { if (u.docChanged) callbacks.current.onChange?.(u.state.doc.toString()); }),
      EditorState.readOnly.of(!!readOnly),
      EditorView.editable.of(!readOnly),
    ];
    const v = new EditorView({ state: EditorState.create({ doc: value, extensions }), parent: host.current! });
    view.current = v;
    handleRef?.({
      insert: (text) => {
        const { from, to } = v.state.selection.main;
        if (text === "\t") text = "    ";
        v.dispatch({ changes: { from, to, insert: text }, selection: { anchor: from + text.length } });
        v.focus();
      },
      focus: () => v.focus(),
      undo: () => { undo(v); v.focus(); },
    });
    return () => { v.destroy(); view.current = null; handleRef?.(null); };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [readOnly]);

  // External value changes (reset, load) replace the doc.
  useEffect(() => {
    const v = view.current;
    if (v && v.state.doc.toString() !== value) v.dispatch({ changes: { from: 0, to: v.state.doc.length, insert: value } });
  }, [value]);

  useEffect(() => {
    view.current?.dispatch({ effects: setErrorLine.of(errorLine ?? null) });
  }, [errorLine]);

  useEffect(() => {
    const mq = window.matchMedia?.(NARROW);
    if (!mq) return;
    const sync = () => view.current?.dispatch({ effects: wrapSlot.current.reconfigure(mq.matches ? EditorView.lineWrapping : []) });
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);

  useEffect(() => {
    let alive = true;
    if (!vim) { view.current?.dispatch({ effects: vimSlot.current.reconfigure([]) }); return; }
    void loadVim().then((ext) => { if (alive) view.current?.dispatch({ effects: vimSlot.current.reconfigure(ext) }); });
    return () => { alive = false; };
  }, [vim, readOnly]);

  return <div ref={host} className="h-full min-h-0 overflow-hidden" />;
}
