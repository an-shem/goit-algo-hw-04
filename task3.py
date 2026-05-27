import random
from timeit import timeit


def insertion_sort(lst):
    for i in range(1, len(lst)):
        key = lst[i]
        j = i - 1
        while j >= 0 and key < lst[j]:
            lst[j + 1] = lst[j]
            j -= 1
        lst[j + 1] = key
    return lst


def merge_sort(arr):
    if len(arr) <= 1:
        return arr
    mid = len(arr) // 2
    left = merge_sort(arr[:mid])
    right = merge_sort(arr[mid:])
    # merge
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def timsort_sorted(arr):
    return sorted(arr)


def make_nearly_sorted(sort_arr):
    data = sort_arr[:]
    n = len(data)
    if n < 2:
        return data
    swaps = max(10, n // 100)
    for _ in range(swaps):
        i = random.randrange(n)
        j = random.randrange(n)
        data[i], data[j] = data[j], data[i]
    return data


def measure_ms(func, arr, number=50):
    total_s = timeit(lambda: func(arr.copy()), number=number)
    time = (total_s / number) * 1000.0
    return (func.__name__, time)


def pick_repeats(n: int) -> int:
    if n <= 1_000:
        return 50
    if n <= 5_000:
        return 10
    if n <= 20_000:
        return 3
    return 1


functions_arr = [insertion_sort, merge_sort, timsort_sorted]

functions_name_dict = {
    "insertion_sort": "Insertion sort",
    "merge_sort": "Merge sort",
    "timsort_sorted": "Timsort (sorted)",
}

dataset_name_arr = ["random", "sorted", "reversed", "nearly_sorted"]


def determine_winner(n, repeats):
    res = {
        "quantity": n,
    }
    random_arr = [random.randint(0, 10**6) for _ in range(n)]
    sorted_arr = sorted(random_arr)
    reversed_arr = sorted_arr[::-1]
    nearly_sorted_arr = make_nearly_sorted(sorted_arr)

    res["random"] = sorted(
        [measure_ms(func, random_arr, repeats) for func in functions_arr],
        key=lambda t: t[1],
    )
    res["sorted"] = sorted(
        [measure_ms(func, sorted_arr, repeats) for func in functions_arr],
        key=lambda t: t[1],
    )
    res["reversed"] = sorted(
        [measure_ms(func, reversed_arr, repeats) for func in functions_arr],
        key=lambda t: t[1],
    )
    res["nearly_sorted"] = sorted(
        [measure_ms(func, nearly_sorted_arr, repeats) for func in functions_arr],
        key=lambda t: t[1],
    )
    return res


def main():
    random.seed(42)
    sizes = [
        100,
        1_000,
        5_000,
        10_000,
    ]
    print("Початок перевірки функцій сортування.")
    print("-" * 50)
    for n in sizes:
        repeats = pick_repeats(n)
        result = determine_winner(n, repeats)
        print(f"\nN = {result['quantity']} (repeats = {repeats})")
        for algorithm_name in dataset_name_arr:
            print(f"Dataset: {algorithm_name}")
            for name, ms in result[algorithm_name]:
                print(f"    {functions_name_dict[name]:<18} : {ms:10.3f} ms")
            winner = result[algorithm_name][0]
            print(
                f"    -> Winner: {functions_name_dict[winner[0]]} ({winner[1]:.3f} ms)"
            )
        print("-" * 50)
    print("Завершення перевірки функцій сортування.")
    print()
    print(
        """
З результатів проведеного вище порівняльного дослідження, 
ми можемо зробити чіткий висновок, що вбудовані в Python 
функції сортування sorted та list.sort, які використовують 
гібридний алгоритм сортування Timsort, майже завжди виграють 
по швидкості у методів сортування злиттям та вставками.
          """
    )


if __name__ == "__main__":
    main()
