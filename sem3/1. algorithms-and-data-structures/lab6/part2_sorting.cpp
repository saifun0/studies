#include <iostream>
#include <windows.h>
#include <cstdlib>
#include <chrono>
#include <iomanip>

using namespace std;
using namespace chrono;

// Пузырьковая сортировка с флагом обмена: лучший случай O(n), средний и худший O(n^2)
void bubbleSort(int arr[], int n) {
    for (int i = 0; i < n - 1; i++) {
        bool swapped = false;
        // После i-го прохода последние i элементов уже стоят на своих местах
        for (int j = 0; j < n - i - 1; j++) {
            if (arr[j] > arr[j + 1]) {
                swap(arr[j], arr[j + 1]);
                swapped = true;
            }
        }
        if (!swapped) break; // обменов не было, массив уже отсортирован
    }
}

// Сортировка вставками: лучший случай O(n), средний и худший O(n^2)
void insertionSort(int arr[], int n) {
    for (int i = 1; i < n; i++) {
        int key = arr[i];
        int j = i - 1;
        // Сдвигаем вправо все элементы отсортированной части, которые больше key
        while (j >= 0 && arr[j] > key) {
            arr[j + 1] = arr[j];
            j--;
        }
        arr[j + 1] = key;
    }
}

// Сортировка выбором: всегда O(n^2) сравнений, но не больше n - 1 обменов
void selectionSort(int arr[], int n) {
    for (int i = 0; i < n - 1; i++) {
        int minIndex = i;
        // Ищем минимум в неотсортированной части
        for (int j = i + 1; j < n; j++) {
            if (arr[j] < arr[minIndex]) {
                minIndex = j;
            }
        }
        if (minIndex != i) {
            swap(arr[i], arr[minIndex]);
        }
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

// Замер времени сортировки на копии массива (исходный массив не портится)
long long measureTime(void (*sortFunc)(int[], int), const int arr[], int n, bool& ok) {
    int* copy = new int[n];
    for (int i = 0; i < n; i++) copy[i] = arr[i];

    auto start = high_resolution_clock::now();
    sortFunc(copy, n);
    auto end = high_resolution_clock::now();

    ok = isSorted(copy, n);
    delete[] copy;
    return duration_cast<microseconds>(end - start).count();
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows
    srand(42); // фиксированное зерно, чтобы результаты можно было повторить

    // Проверка корректности на небольшом массиве
    int demo[] = {64, 34, 25, 12, 22, 11, 90, 5};
    int demoSize = sizeof(demo) / sizeof(demo[0]);

    cout << "Исходный массив: ";
    printArray(demo, demoSize);

    const char* names[] = {"Пузырьковая", "Вставками", "Выбором"};
    void (*sorts[])(int[], int) = {bubbleSort, insertionSort, selectionSort};

    for (int s = 0; s < 3; s++) {
        int copy[8];
        for (int i = 0; i < demoSize; i++) copy[i] = demo[i];
        sorts[s](copy, demoSize);
        cout << names[s] << ": ";
        printArray(copy, demoSize);
    }

    // Дополнительное задание варианта 1: сравнение на случайных массивах
    cout << "\nСравнение производительности на случайном массиве (время в мкс):" << endl;
    // Шапка выровнена пробелами вручную: setw считает байты, а кириллица в UTF-8 занимает 2 байта
    cout << "N         Пузырьковая     Вставками       Выбором" << endl;
    cout << left;

    int sizes[] = {1000, 5000, 10000, 20000};
    for (int n : sizes) {
        int* arr = new int[n];
        for (int i = 0; i < n; i++) arr[i] = rand() % n;

        cout << setw(10) << n;
        for (int s = 0; s < 3; s++) {
            bool ok = false;
            long long t = measureTime(sorts[s], arr, n, ok);
            cout << setw(16) << (ok ? to_string(t) : string("ОШИБКА"));
        }
        cout << endl;

        delete[] arr;
    }

    return 0;
}
