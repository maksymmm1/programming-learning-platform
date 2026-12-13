
import { basicSetup } from "https://esm.sh/codemirror";
import { EditorView } from "https://esm.sh/@codemirror/view";
import { EditorState } from "https://esm.sh/@codemirror/state";
import { python } from "https://esm.sh/@codemirror/lang-python";

const editorElement = document.getElementById("code-editor");

if (editorElement) {
    const problemId = editorElement.dataset.problemId;

    const initialCode = "";

    // Remove an existing editor instance.
    if (window.codeEditor) {
        window.codeEditor.destroy();
        window.codeEditor = null;
    }

    // Store the current problem ID.
    window.currentProblemId = problemId;

    // Create a new editor with a fresh state.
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

    // Verify that the editor belongs to the current problem.
    if (window.currentProblemId !== problemId) {
        editor.destroy();
    }
}
