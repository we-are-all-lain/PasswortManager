from crypto import check_master_password

def login(master_password: str) -> bool:
    if not master_password:
        return False

    return check_master_password(master_password)