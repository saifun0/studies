#include <iostream>
#include <windows.h>
#include <cstdlib>
#include <chrono>
#include <iomanip>

using namespace std;
using namespace chrono;

// Хеш-таблица с методом цепочек (та же, что в part2, без вывода и статистики)
class HashTable {
private:
    struct Node {
        int key;
        int value;
        Node* next;
        Node(int k, int v) : key(k), value(v), next(nullptr) {}
    };

    Node** table;
    int capacity;
    int count;

    int hash(int key) const {
        return ((key % capacity) + capacity) % capacity;
    }

public:
    HashTable(int size) : capacity(size), count(0) {
        table = new Node*[capacity];
        for (int i = 0; i < capacity; i++) table[i] = nullptr;
    }

    HashTable(const HashTable&) = delete;
    HashTable& operator=(const HashTable&) = delete;

    ~HashTable() {
        for (int i = 0; i < capacity; i++) {
            Node* current = table[i];
            while (current != nullptr) {
                Node* temp = current;
                current = current->next;
                delete temp;
            }
        }
        delete[] table;
    }

    void insert(int key, int value) {
        int index = hash(key);
        for (Node* cur = table[index]; cur != nullptr; cur = cur->next) {
            if (cur->key == key) {
                cur->value = value;
                return;
            }
        }
        Node* newNode = new Node(key, value);
        newNode->next = table[index];
        table[index] = newNode;
        count++;
    }

    bool find(int key, int& result) const {
        for (Node* cur = table[hash(key)]; cur != nullptr; cur = cur->next) {
            if (cur->key == key) {
                result = cur->value;
                return true;
            }
        }
        return false;
    }
};

// Итеративный двоичный поиск, O(log n)
int binarySearch(const int arr[], int n, int target) {
    int left = 0, right = n - 1;
    while (left <= right) {
        int mid = left + (right - left) / 2;
        if (arr[mid] == target) return mid;
        if (arr[mid] < target) left = mid + 1;
        else right = mid - 1;
    }
    return -1;
}

// Наименьшее простое число, не меньшее n (размер таблицы)
int nextPrime(int n) {
    if (n < 2) return 2;
    while (true) {
        bool prime = true;
        for (int d = 2; d * d <= n; d++) {
            if (n % d == 0) {
                prime = false;
                break;
            }
        }
        if (prime) return n;
        n++;
    }
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows
    srand(42);

    const int Q = 1000000; // количество запросов на каждый размер

    cout << "Q = " << Q << " запросов: половина - существующие ключи, половина - случайные числа" << endl;
    cout << "Так как Q = 10^6, время в мс численно равно среднему времени одного запроса в нс" << endl << endl;
    // Шапка выровнена вручную: setw считает байты, а кириллица в UTF-8 занимает 2 байта
    cout << "N         Двоичный, мс    Хеш, мс         Двоичный / Хеш  Найдено" << endl;

    int sizes[] = {1000, 10000, 100000};
    for (int n : sizes) {
        // Отсортированный массив различных ключей: k[i] = 10 * i + случайное от 0 до 9
        int* keys = new int[n];
        for (int i = 0; i < n; i++) keys[i] = 10 * i + rand() % 10;

        HashTable ht(nextPrime(n));
        for (int i = 0; i < n; i++) ht.insert(keys[i], i);

        // Запросы: четные - существующие ключи, нечетные - случайные числа (почти всегда промах)
        int* queries = new int[Q];
        for (int i = 0; i < Q; i++) {
            if (i % 2 == 0) queries[i] = keys[rand() % n];
            else queries[i] = rand() % (10 * n);
        }

        // Двоичный поиск
        long long foundBinary = 0;
        auto start = high_resolution_clock::now();
        for (int i = 0; i < Q; i++) {
            if (binarySearch(keys, n, queries[i]) != -1) foundBinary++;
        }
        auto end = high_resolution_clock::now();
        long long binaryUs = duration_cast<microseconds>(end - start).count();

        // Поиск в хеш-таблице
        long long foundHash = 0;
        int value;
        start = high_resolution_clock::now();
        for (int i = 0; i < Q; i++) {
            if (ht.find(queries[i], value)) foundHash++;
        }
        end = high_resolution_clock::now();
        long long hashUs = duration_cast<microseconds>(end - start).count();

        // Оба способа должны найти одинаковое количество ключей
        if (foundBinary != foundHash) {
            cout << "ОШИБКА: результаты поиска не совпадают!" << endl;
        }

        cout << left << fixed << setprecision(1)
             << setw(10) << n
             << setw(16) << binaryUs / 1000.0
             << setw(16) << hashUs / 1000.0
             << setw(16) << (double)binaryUs / hashUs
             << foundHash << endl;

        delete[] keys;
        delete[] queries;
    }

    return 0;
}
