#include <iostream>
#include <windows.h>

using namespace std;

int steps = 0; // количество итераций последнего поиска

// Итеративный двоичный поиск в массиве, отсортированном по возрастанию
// Возвращает индекс элемента или -1, если элемент не найден. Время O(log n), память O(1)
int binarySearch(const int arr[], int n, int target) {
    int left = 0;
    int right = n - 1;
    steps = 0;

    while (left <= right) {
        steps++;
        int mid = left + (right - left) / 2; // без переполнения, в отличие от (left + right) / 2

        if (arr[mid] == target) {
            return mid;
        }
        if (arr[mid] < target) {
            left = mid + 1;  // искомое правее середины
        } else {
            right = mid - 1; // искомое левее середины
        }
    }
    return -1; // интервал поиска опустел
}

// Вывод результата одного поиска
void printSearch(const int arr[], int n, int target) {
    int index = binarySearch(arr, n, target);
    cout << "Поиск " << target << ": ";
    if (index == -1) {
        cout << "не найден";
    } else {
        cout << "индекс " << index;
    }
    cout << " (итераций: " << steps << ")" << endl;
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows

    int arr[] = {1, 3, 5, 7, 9, 11, 13, 15, 17, 19};
    int n = sizeof(arr) / sizeof(arr[0]);

    cout << "Массив: ";
    for (int i = 0; i < n; i++) cout << arr[i] << " ";
    cout << endl << endl;

    // Обычные случаи
    printSearch(arr, n, 7);
    printSearch(arr, n, 13);

    // Граничные случаи: первый и последний элементы
    cout << "\nГраничные случаи:" << endl;
    printSearch(arr, n, 1);
    printSearch(arr, n, 19);

    // Элемента нет: меньше минимума, больше максимума, между соседями
    cout << "\nЭлемент отсутствует:" << endl;
    printSearch(arr, n, 0);
    printSearch(arr, n, 100);
    printSearch(arr, n, 8);

    // Массив из одного элемента и пустой массив
    cout << "\nОсобые массивы:" << endl;
    int one[] = {42};
    cout << "Один элемент, ";
    printSearch(one, 1, 42);
    cout << "Один элемент, ";
    printSearch(one, 1, 5);
    cout << "Пустой массив, ";
    printSearch(nullptr, 0, 5);

    // Количество итераций на большом массиве не превышает log2(n) + 1
    cout << "\nБольшой массив (n = 1 000 000, элементы 0, 2, 4, ...):" << endl;
    const int BIG = 1000000;
    int* big = new int[BIG];
    for (int i = 0; i < BIG; i++) big[i] = i * 2;

    printSearch(big, BIG, 0);
    printSearch(big, BIG, 1234566);
    printSearch(big, BIG, 1999998);
    printSearch(big, BIG, 777);
    cout << "Теоретический максимум итераций: floor(log2(1 000 000)) + 1 = 20" << endl;

    delete[] big;
    return 0;
}
