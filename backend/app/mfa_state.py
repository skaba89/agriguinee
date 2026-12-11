from uuid import UUID

def consume_counter(cursor,user_id:UUID,counter:int):
    """Call in the same auth transaction as verified TOTP and session issuance."""
    if type(counter) is not int or not 0<=counter<2**63:
        raise ValueError("Invalid counter")
    cursor.execute("UPDATE agri.mfa_totp_state SET last_counter=%s WHERE user_id=%s AND last_counter<%s RETURNING user_id",(counter,user_id,counter))
    return cursor.fetchone() is not None
