from security import hash_password, verify_password


password = "TestPassword123!"


# TEST 1: Hash password

hashed = hash_password(password)

print("Original password:", password)
print("Hashed password:", hashed)

assert hashed != password


# TEST 2: Correct password

correct = verify_password(password, hashed)

print("Correct password:", correct)

assert correct is True


# TEST 3: Incorrect password

incorrect = verify_password("WrongPassword", hashed)

print("Incorrect password:", incorrect)

assert incorrect is False


# TEST 4: Verify salting

second_hash = hash_password(password)

print("Second hash:", second_hash)

assert hashed != second_hash

assert verify_password(password, second_hash) is True


print("ALL SECURITY TESTS PASSED")