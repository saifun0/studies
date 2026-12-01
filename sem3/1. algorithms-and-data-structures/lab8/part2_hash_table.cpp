#include <iostream>
#include <windows.h>
#include <cstdlib>

using namespace std;

// Хеш-таблица с разрешением коллизий методом цепочек (ключ int, значение int)
class HashTable {
private:
    // Узел цепочки (односвязный список внутри бакета)
    struct Node {
        int key;
        int value;
        Node* next;
        Node(int k, int v) : key(k), value(v), next(nullptr) {}
    };

    Node** table;  // массив бакетов, каждый бакет - голова цепочки
    int capacity;  // количество бакетов (простое число)
    int count;     // количество хранимых пар

    // Хеш-функция деления. Для отрицательных ключей % дает отрицательный остаток,
    // поэтому прибавляем capacity и берем остаток еще раз. Сложность O(1)
    int hash(int key) const {
        return ((key % capacity) + capacity) % capacity;
    }

public:
    HashTable(int size = 11) : capacity(size), count(0) {
        table = new Node*[capacity];
        for (int i = 0; i < capacity; i++) {
            table[i] = nullptr;
        }
    }

    // Копирование запрещено: иначе две таблицы удалят одни и те же узлы
    HashTable(const HashTable&) = delete;
    HashTable& operator=(const HashTable&) = delete;

    // Деструктор освобождает все узлы всех цепочек, сложность O(n + m)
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

    // Вставка или обновление значения, в среднем O(1)
    void insert(int key, int value) {
        int index = hash(key);
        Node* current = table[index];
        while (current != nullptr) {
            if (current->key == key) {
                current->value = value; // ключ уже есть, обновляем значение
                return;
            }
            current = current->next;
        }
        // Новый узел добавляем в начало цепочки за O(1)
        Node* newNode = new Node(key, value);
        newNode->next = table[index];
        table[index] = newNode;
        count++;
    }

    // Поиск: true и значение в result, если ключ найден. В среднем O(1)
    bool find(int key, int& result) const {
        Node* current = table[hash(key)];
        while (current != nullptr) {
            if (current->key == key) {
                result = current->value;
                return true;
            }
            current = current->next;
        }
        return false;
    }

    // Удаление по ключу: true, если ключ был в таблице. В среднем O(1)
    bool remove(int key) {
        int index = hash(key);
        Node* current = table[index];
        Node* prev = nullptr;
        while (current != nullptr) {
            if (current->key == key) {
                if (prev == nullptr) {
                    table[index] = current->next; // удаляем голову цепочки
                } else {
                    prev->next = current->next;   // удаляем из середины или конца
                }
                delete current;
                count--;
                return true;
            }
            prev = current;
            current = current->next;
        }
        return false;
    }

    int size() const { return count; }
    bool isEmpty() const { return count == 0; }

    // Коэффициент загрузки: среднее число элементов на один бакет
    double loadFactor() const { return (double)count / capacity; }

    // Длина самой длинной цепочки (показатель качества хеш-функции), O(n + m)
    int maxChainLength() const {
        int maxLen = 0;
        for (int i = 0; i < capacity; i++) {
            int len = 0;
            for (Node* cur = table[i]; cur != nullptr; cur = cur->next) len++;
            if (len > maxLen) maxLen = len;
        }
        return maxLen;
    }

    // Количество пустых бакетов
    int emptyBuckets() const {
        int empty = 0;
        for (int i = 0; i < capacity; i++) {
            if (table[i] == nullptr) empty++;
        }
        return empty;
    }

    // Вывод всех бакетов с цепочками
    void print() const {
        for (int i = 0; i < capacity; i++) {
            cout << "[" << i << "]: ";
            Node* current = table[i];
            if (current == nullptr) cout << "-";
            while (current != nullptr) {
                cout << "(" << current->key << ", " << current->value << ")";
                if (current->next != nullptr) cout << " -> ";
                current = current->next;
            }
            cout << endl;
        }
    }
};

// Вывод результата поиска по ключу
void printFind(const HashTable& ht, int key) {
    int value;
    if (ht.find(key, value)) {
        cout << "find(" << key << ") = " << value << endl;
    } else {
        cout << "find(" << key << "): ключ не найден" << endl;
    }
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows

    HashTable ht(7); // 7 бакетов, чтобы коллизии было хорошо видно

    // Ключи 3, 10, 17, 24 дают одинаковый хеш 3 (коллизия)
    ht.insert(3, 300);
    ht.insert(10, 1000);
    ht.insert(17, 1700);
    ht.insert(24, 2400);
    ht.insert(5, 500);
    ht.insert(8, 800);
    ht.insert(-4, -400); // отрицательный ключ: (-4 % 7 + 7) % 7 = 3

    cout << "Таблица после вставки (размер " << ht.size() << "):" << endl;
    ht.print();
    cout << "Коэффициент загрузки: " << ht.loadFactor() << endl;

    // Обновление значения по существующему ключу
    ht.insert(10, 9999);
    cout << "\nПосле insert(10, 9999) размер не изменился: " << ht.size() << endl;

    // Поиск
    cout << "\nПоиск:" << endl;
    printFind(ht, 10);
    printFind(ht, 24);
    printFind(ht, -4);
    printFind(ht, 42);

    // Удаление: голова цепочки, середина цепочки, отсутствующий ключ
    cout << "\nУдаление:" << endl;
    cout << "remove(-4): " << (ht.remove(-4) ? "удален" : "не найден") << endl;
    cout << "remove(10): " << (ht.remove(10) ? "удален" : "не найден") << endl;
    cout << "remove(42): " << (ht.remove(42) ? "удален" : "не найден") << endl;
    cout << "\nТаблица после удаления (размер " << ht.size() << "):" << endl;
    ht.print();

    // Проверка равномерности хеш-функции на 10000 случайных ключах
    srand(42);
    const int N = 10000;
    HashTable big(10007); // простое число, близкое к N
    for (int i = 0; i < N; i++) {
        big.insert(rand() * 32768 + rand(), i); // случайный ключ до 2^30
    }
    cout << "\nПроверка распределения (" << big.size() << " ключей, 10007 бакетов):" << endl;
    cout << "Коэффициент загрузки: " << big.loadFactor() << endl;
    cout << "Самая длинная цепочка: " << big.maxChainLength() << endl;
    cout << "Пустых бакетов: " << big.emptyBuckets() << endl;

    return 0;
}
