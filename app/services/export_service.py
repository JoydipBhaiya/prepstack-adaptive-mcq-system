import os
import json


OUTPUT_ROOT = "outputs"


def export_iteration_output(
    iteration_name,
    questions,
    kb_snapshot
):

    folder_path = os.path.join(
        OUTPUT_ROOT,
        iteration_name
    )

    os.makedirs(
        folder_path,
        exist_ok=True
    )

    questions_file = os.path.join(
        folder_path,
        f"questions_{iteration_name}.json"
    )

    kb_file = os.path.join(
        folder_path,
        f"kb_snapshot_{iteration_name}.json"
    )

    with open(
        questions_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            questions,
            f,
            indent=4
        )

    with open(
        kb_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            kb_snapshot,
            f,
            indent=4
        )

    return {

        "questions_file": questions_file,

        "kb_snapshot_file": kb_file
    }