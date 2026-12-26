START_NUMBER = 1
END_NUMBER = 100


def is_prime(number):
    if number < 2:
        return False

    for divisor in range(2, int(number**0.5) + 1):
        if number % divisor == 0:
            return False

    return True


prime_numbers = [
    number
    for number in range(START_NUMBER, END_NUMBER + 1)
    if is_prime(number)
]

print(f"Prime numbers from {START_NUMBER} to {END_NUMBER}:")
print(*prime_numbers)
