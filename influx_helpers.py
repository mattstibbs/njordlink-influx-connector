def sanitise_field_keys(payload: dict) -> dict:
    """
    Return a copy of `payload` with spaces in keys replaced by underscores.
    Only touches the top level, which is what Influx expects for fields.
    """
    return {
        (k.replace(" ", "_") if isinstance(k, str) else k): v
        for k, v in payload.items()
    }