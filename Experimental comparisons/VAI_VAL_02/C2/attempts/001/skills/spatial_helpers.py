"""Small dependency-free safeguards for cluster-result joins."""


def alignment_error(input_ids, labels, output_ids):
    """Return a diagnostic string for an unsafe ID/label alignment, else None."""
    input_ids = list(input_ids)
    labels = list(labels)
    output_ids = list(output_ids)
    if len(input_ids) != len(labels):
        return "input_ids and labels must have equal length"
    try:
        if len(set(input_ids)) != len(input_ids):
            return "input_ids must be unique"
        if len(set(output_ids)) != len(output_ids):
            return "output_ids must be unique"
    except TypeError:
        return "IDs must be hashable"
    if set(input_ids) != set(output_ids):
        return "input and output ID sets must match exactly"
    return None


def align_labels(input_ids, labels, output_ids):
    """Return labels ordered like output_ids; reject ambiguous/incomplete joins.

    IDs must be hashable and unique in both sequences, and the two ID sets
    must match exactly. Label values (including -1/None) are passed through.
    """
    input_ids = list(input_ids)
    labels = list(labels)
    output_ids = list(output_ids)
    error = alignment_error(input_ids, labels, output_ids)
    if error is not None:
        raise ValueError(error)
    by_id = dict(zip(input_ids, labels))
    return [by_id[key] for key in output_ids]
