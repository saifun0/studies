#include <iostream>
#include <windows.h>
#include <cstdlib>
#include <chrono>
#include <string>

using namespace std;
using namespace chrono;

long long comparisons = 0; // счетчик сравнений элементов массива

// Разбиение Ломуто относительно arr[high], сложность O(n)
int partitionLast(int arr[], int low, int high) {
    int pivot = arr[high];
    int i = low - 1;
    for (int j = low; j < high; j++) {
        comparisons++;
        if (arr[j] <= pivot) {
            i++;
            swap(arr[i], arr[j]);
        }
    }
    swap(arr[i + 1], arr[high]);
    return i + 1;
}

// Стратегия 1: опорный элемент - последний
int pivotLast(int arr[], int low, int high) {
    return partitionLast(arr, low, high);
}

// Стратегия 2: случайный опорный элемент (переносим его в конец и делим как обычно)
int pivotRandom(int arr[], int low, int high) {
    int r = low + rand() % (high - low + 1);
    swap(arr[r], arr[high]);
    return partitionLast(arr, low, high);
}

// Стратегия 3: медиана из трех (первый, средний, последний)
int pivotMedianOfThree(int arr[], int low, int high) {
    int mid = low + (high - low) / 2;
    // Упорядочиваем три элемента так, чтобы arr[low] <= arr[mid] <= arr[high]
    comparisons += 3;
    if (arr[low] > arr[mid]) swap(arr[low], arr[mid]);
    if (arr[low] > arr[high]) swap(arr[low], arr[high]);
    if (arr[mid] > arr[high]) swap(arr[mid], arr[high]);
    swap(arr[mid], arr[high]); // медиана уходит в конец и становится опорной
    return partitionLast(arr, low, high);
}

// Быстрая сортировка с передачей стратегии выбора опорного элемента
void quickSort(int arr[], int low, int high, int (*partitionFunc)(int[], int, int)) {
    if (low < high) {
        int pi = partitionFunc(arr, low, high);
        quickSort(arr, low, pi - 1, partitionFunc);
        quickSort(arr, pi + 1, high, partitionFunc);
    }
}

// Слияние двух отсортированных половин [left..mid] и [mid+1..right], O(n)
void merge(int arr[], int left, int mid, int right) {
    int n1 = mid - left + 1;
    int n2 = right - mid;
    int* L = new int[n1];
    int* R = new int[n2];

    for (int i = 0; i < n1; i++) L[i] = arr[left + i];
    for (int j = 0; j < n2; j++) R[j] = arr[mid + 1 + j];

    int i = 0, j = 0, k = left;
    while (i < n1 && j < n2) {
        comparisons++;
        if (L[i] <= R[j]) arr[k++] = L[i++]; // <= сохраняет устойчивость
        else arr[k++] = R[j++];
    }
    while (i < n1) arr[k++] = L[i++];
    while (j < n2) arr[k++] = R[j++];

    delete[] L; // освобождаем временные массивы, иначе утечка памяти
    delete[] R;
}

// Сортировка слиянием: всегда O(n log n), дополнительная память O(n)
void mergeSort(int arr[], int left, int right) {
    if (left < right) {
        int mid = left + (right - left) / 2;
        mergeSort(arr, left, mid);
        mergeSort(arr, mid + 1, right);
        merge(arr, left, mid, right);
    }
}

// Просеивание вниз для max-heap размера n, O(log n)
void heapify(int arr[], int n, int i) {
    int largest = i;
    int left = 2 * i + 1;
    int right = 2 * i + 2;

    if (left < n) {
        comparisons++;
        if (arr[left] > arr[largest]) largest = left;
    }
    if (right < n) {
        comparisons++;
        if (arr[right] > arr[largest]) largest = right;
    }

    if (largest != i) {
        swap(arr[i], arr[largest]);
        heapify(arr, n, largest);
    }
}

// Пирамидальная сортировка: всегда O(n log n), дополнительная память O(1)
void heapSort(int arr[], int n) {
    for (int i = n / 2 - 1; i >= 0; i--) heapify(arr, n, i); // построение кучи за O(n)
    for (int i = n - 1; i > 0; i--) {
        swap(arr[0], arr[i]); // максимум уходит в конец
        heapify(arr, i, 0);   // восстанавливаем кучу на оставшейся части
    }
}

bool isSorted(const int arr[], int n) {
    for (int i = 1; i < n; i++) {
        if (arr[i - 1] > arr[i]) return false;
    }
    return true;
}

void printArray(const int arr[], int n) {
    for (int i = 0; i < n; i++) cout << arr[i] << " ";
    cout << endl;
}

// Тип набора данных для эксперимента
enum DataType { RANDOM, SORTED, REVERSED };

void fillArray(int arr[], int n, DataType type) {
    for (int i = 0; i < n; i++) {
        if (type == RANDOM) arr[i] = rand() % (n * 10);
        else if (type == SORTED) arr[i] = i;
        else arr[i] = n - i;
    }
}

// Результат одного замера
struct Result {
    long long timeUs;
    long long comps;
    bool ok;
};

// Номер алгоритма: 0-2 - быстрая с разными опорными, 3 - слиянием, 4 - пирамидальная
Result runSort(int algo, const int src[], int n) {
    int* copy = new int[n];
    for (int i = 0; i < n; i++) copy[i] = src[i];

    comparisons = 0;
    auto start = high_resolution_clock::now();
    if (algo == 0) quickSort(copy, 0, n - 1, pivotLast);
    else if (algo == 1) quickSort(copy, 0, n - 1, pivotRandom);
    else if (algo == 2) quickSort(copy, 0, n - 1, pivotMedianOfThree);
    else if (algo == 3) mergeSort(copy, 0, n - 1);
    else heapSort(copy, n);
    auto end = high_resolution_clock::now();

    Result r = {duration_cast<microseconds>(end - start).count(), comparisons, isSorted(copy, n)};
    delete[] copy;
    return r;
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows
    srand(42);

    // Проверка всех трех стратегий на небольшом массиве
    int demo[] = {64, 34, 25, 12, 22, 11, 90, 5};
    int n = sizeof(demo) / sizeof(demo[0]);
    cout << "Исходный массив: ";
    printArray(demo, n);

    const string names[] = {
        "Быстрая (последний)",
        "Быстрая (случайный)",
        "Быстрая (медиана трех)",
        "Слиянием",
        "Пирамидальная"
    };

    for (int algo = 0; algo < 5; algo++) {
        int copy[8];
        for (int i = 0; i < n; i++) copy[i] = demo[i];
        if (algo == 0) quickSort(copy, 0, n - 1, pivotLast);
        else if (algo == 1) quickSort(copy, 0, n - 1, pivotRandom);
        else if (algo == 2) quickSort(copy, 0, n - 1, pivotMedianOfThree);
        else if (algo == 3) mergeSort(copy, 0, n - 1);
        else heapSort(copy, n);
        cout << names[algo] << ": ";
        printArray(copy, n);
    }

    // Сравнение стратегий выбора опорного элемента на разных данных
    // На отсортированных данных стратегия "последний" дает глубину рекурсии N,
    // при N = 50000 это уже переполняет стек (1 МБ по умолчанию в Windows)
    const int N = 10000;
    const string typeNames[] = {"случайный", "отсортированный", "обратный"};

    int* arr = new int[N];
    for (int t = 0; t < 3; t++) {
        fillArray(arr, N, (DataType)t);
        cout << "\nМассив: " << typeNames[t] << ", N = " << N << endl;
        for (int algo = 0; algo < 5; algo++) {
            Result r = runSort(algo, arr, N);
            cout << names[algo] << " | время: " << r.timeUs << " мкс"
                 << " | сравнений: " << r.comps
                 << " | " << (r.ok ? "OK" : "ОШИБКА") << endl;
        }
    }
    delete[] arr;

    return 0;
}
