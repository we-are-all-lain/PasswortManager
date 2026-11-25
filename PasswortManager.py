import string


def check_password(password):
    errors = []
    has_special = any(char in string.punctuation for char in password)
   #Prüfung 1: 12 Zeichen
    if len(password) < 12:
        errors.append("Das Passwort muss mindestens 12 Zeichen lang sein.")
    if not has_special:
        errors.append("Das Passwort muss mindestens ein Sonderzeichen beinhalten")

    if len(errors) == 0:
        return True, "Passwort ist sicher!"
    else:
        return False, errors


test_pw = "ichbineinwunderschoenespassword!"
is_valid, message = check_password(test_pw)

print("Gültig?", is_valid)
print("Feedback:", message)