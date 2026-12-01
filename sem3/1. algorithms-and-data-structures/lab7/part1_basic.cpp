#include <iostream>
#include <windows.h>
#include <cstdlib>
#include <chrono>

using namespace std;
using namespace chrono;

// Разбиение Ломуто: опорный элемент - последний в диапазоне, сложность O(n)
int partition(int arr[], int low, int high) {
    int pivot = arr[high];
    int i = low - 1; // граница зоны элементов, которые <= pivot

    for (int j = low; j < high; j++) {
        if (arr[j] <= pivot) {
            i++;
            swap(arr[i], arr[j]);
        }
    }
    swap(arr[i + 1], arr[high]); // ставим опорный элемент на его итоговое место
    return i + 1;
}

// Быстрая сортировка: в среднем O(n log n), в худшем O(n^2)
void quickSort(int arr[], int low, int high) {
    if (low < high) {
        int pi = partition(arr, low, high);
        quickSort(arr, low, pi - 1);  // левая часть: элементы <= pivot
        quickSort(arr, pi + 1, high); // правая часть: элементы > pivot
    }
}

// Проверка, что массив отсортирован по возрастанию, O(n)
bool isSorted(const int arr[], int n) {
    for (int i = 1; i < n; i++) {
        if (arr[i - 1] > arr[i]) return false;
    }
    return true;
}

void printArray(const int arr[], int n) {
    for (int i = 0; i < n; i++) {
        cout << arr[i] << " ";
    }
    cout << endl;
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows
    srand(42); // фиксированное зерно для повторяемости результатов

    // Проверка на небольшом массиве
    int demo[] = {64, 34, 25, 12, 22, 11, 90, 5};
    int n = sizeof(demo) / sizeof(demo[0]);
    cout << "До сортировки:    ";
    printArray(demo, n);
    quickSort(demo, 0, n - 1);
    cout << "После сортировки: ";
    printArray(demo, n);

    // Граничные случаи: один элемент, одинаковые элементы, отрицательные числа
    int single[] = {7};
    quickSort(single, 0, 0);
    cout << "\nОдин элемент: ";
    printArray(single, 1);

    int same[] = {3, 3, 3, 3, 3};
    quickSort(same, 0, 4);
    cout << "Одинаковые элементы: ";
    printArray(same, 5);

    int negative[] = {5, -2, 0, -10, 8, -2};
    quickSort(negative, 0, 5);
    cout << "Отрицательные числа: ";
    printArray(negative, 6);

    // Тестирование на случайных массивах размеров 100, 1000, 10000
    cout << "\nБыстрая сортировка на случайных массивах:" << endl;
    int sizes[] = {100, 1000, 10000};
    for (int size : sizes) {
        int* arr = new int[size];
        for (int i = 0; i < size; i++) arr[i] = rand() % (size * 10);

        auto start = high_resolution_clock::now();
        quickSort(arr, 0, size - 1);
        auto end = high_resolution_clock::now();

        cout << "N = " << size
             << " | время: " << duration_cast<microseconds>(end - start).count() << " мкс"
             << " | отсортирован: " << (isSorted(arr, size) ? "да" : "нет") << endl;

        delete[] arr;
    }

    return 0;
}
