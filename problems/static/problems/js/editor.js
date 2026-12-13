import { basicSetup } from "https://esm.sh/codemirror";
import { EditorView } from "https://esm.sh/@codemirror/view";
import { EditorState } from "https://esm.sh/@codemirror/state";
import { python } from "https://esm.sh/@codemirror/lang-python";

const editorElement = document.getElementById("code-editor");

if (editorElement) {
    const initialCode = `a, b = map(int, input().split())
print(a + b)`;

    const editor = new EditorView({
        state: EditorState.create({
            doc: initialCode,
            extensions: [
                basicSetup,
                python(),
                EditorView.theme({
                    "&": {
                        fontSize: "14px"
                    },
                    ".cm-content": {
                        padding: "12px"
                    }
                })
            ]
        }),
        parent: editorElement
    });

    window.codeEditor = editor;
}
