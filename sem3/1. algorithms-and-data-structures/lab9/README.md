# Лабораторная работа №9: Бинарное дерево. Обходы. BST

[К разделу АСД](../README.md) / [Семестр 3](../../README.md)

Дисциплина: Алгоритмы и структуры данных (семестр 3)  
Студент: Гаджиев Магомед Исламович  
Группа: ПИЖ-б-о-25-2(2)  
Вариант: 1  
Язык и компилятор: C++17, MinGW `g++`  
Репозиторий: [saifun0/studies (lab9)](https://github.com/saifun0/studies/tree/main/sem3/1.%20algorithms-and-data-structures/lab9)

---

## Содержание
1. [Цель работы](#цель-работы)
2. [Теоретическая часть](#теоретическая-часть)
3. [Постановка задачи](#постановка-задачи)
4. [Структура папки и сборка](#структура-папки-и-сборка)
5. [Листинги программ](#листинги-программ)
6. [Результаты работы](#результаты-работы)
7. [Анализ сложности операций](#анализ-сложности-операций)
8. [Ответы на контрольные вопросы](#ответы-на-контрольные-вопросы)
9. [Выводы](#выводы)

---

## Цель работы

Реализовать структуру данных "бинарное дерево" и четыре способа ее обхода (прямой, симметричный, обратный и уровневый), реализовать бинарное дерево поиска (BST) с операциями вставки, поиска, удаления и визуализацией структуры, а также применить BST для обработки случайной последовательности и проанализировать сложность операций.

---

## Теоретическая часть

Бинарное дерево - иерархическая структура данных, в которой каждый узел хранит значение и не более двух указателей на потомков (`left` и `right`). Основные понятия:

| Термин | Определение |
| :--- | :--- |
| Корень (`root`) | Верхний узел дерева, от которого начинаются все пути |
| Лист (`leaf`) | Узел без потомков (`left == nullptr` и `right == nullptr`) |
| Внутренний узел | Узел, у которого есть хотя бы один потомок |
| Высота дерева | Максимальное число узлов (или ребер) на пути от корня до листа |
| Уровень (`level`) | Расстояние от корня (корень находится на уровне 0) |

Четыре классических обхода дерева:

| Вид обхода | Порядок посещения | Способ реализации |
| :--- | :--- | :--- |
| Прямой (`pre-order`) | Корень -> Левое -> Правое | Рекурсия или явный стек |
| Симметричный (`in-order`) | Левое -> Корень -> Правое | Рекурсия или явный стек |
| Обратный (`post-order`) | Левое -> Правое -> Корень | Рекурсия (удобен для удаления узлов) |
| Уровневый (`level-order`) | По уровням слева направо | Очередь (`std::queue`) |

Бинарное дерево поиска (BST, Binary Search Tree) - бинарное дерево, в котором для каждого узла все ключи в левом поддереве строго меньше ключа узла, а все ключи в правом поддереве строго больше (дубликаты обычно не добавляются). Благодаря этому симметричный обход (`in-order`) выдает элементы в отсортированном по возрастанию порядке, а поиск, вставка и удаление в среднем выполняются за `O(log n)`. При вставке уже отсортированных данных дерево вырождается в цепочку высоты `n`, и сложность падает до `O(n)`.

Удаление узла из BST разбирается на три случая:

| Случай | Описание | Действие |
| :--- | :--- | :--- |
| 1 | Удаляемый узел - лист | Удалить узел и вернуть `nullptr` |
| 2 | У узла один потомок | Удалить узел и поднять его единственного потомка |
| 3 | У узла два потомка | Найти минимум правого поддерева (преемника), перенести его значение в удаляемый узел и рекурсивно удалить преемника |

---

## Постановка задачи

Вариант 1:

1. Часть 1, бинарное дерево и обходы (`part1_binary_tree.cpp`): реализовать `BinaryTree` с обходами `preOrder`, `inOrder`, `postOrder`, `levelOrder` и освобождением памяти в деструкторе; дополнительное задание варианта 1 - вычислить количество узлов (`countNodes`). Проверить работу на дереве из методички, вырожденном дереве-цепочке и пустом дереве.
2. Часть 2, бинарное дерево поиска (`part2_bst.cpp`): реализовать `BST` с обязательными операциями `insert`, `search`, `inOrder`; дополнительное задание варианта 1 - удаление узла `remove` (все три случая). Также добавить вычисление высоты (`getHeight`) и визуализацию дерева в консоли (`printTree`). Продемонстрировать вставку, поиск, удаление листа, узла с одним потомком, узла с двумя потомками, корня, отсутствующего ключа и очистку до пустого дерева.
3. Часть 3, применение BST (`part3_bst_app.cpp`): создать BST из `N = 20` случайных чисел, вывести отсортированную последовательность через симметричный обход, найти минимальный и максимальный элементы, определить высоту дерева, вывести структуру дерева, удалить введенный пользователем элемент и показать дерево после удаления.

---

## Структура папки и сборка

```text
lab9/
├── part1_binary_tree.cpp  # Часть 1: бинарное дерево, 4 обхода и подсчет узлов
├── part2_bst.cpp          # Часть 2: BST (insert, search, remove, printTree)
├── part3_bst_app.cpp      # Часть 3: применение BST на 20 случайных числах
└── README.md              # Отчет по лабораторной работе
```

Команды компиляции и запуска в PowerShell (MinGW `g++`):

```powershell
g++ -Wall -Wextra -std=c++17 part1_binary_tree.cpp -o part1_binary_tree.exe
.\part1_binary_tree.exe

g++ -Wall -Wextra -std=c++17 part2_bst.cpp -o part2_bst.exe
.\part2_bst.exe

g++ -Wall -Wextra -std=c++17 part3_bst_app.cpp -o part3_bst_app.exe
.\part3_bst_app.exe
```

Все три файла собираются без ошибок и предупреждений.

---

## Листинги программ

### Часть 1. Бинарное дерево и обходы (`part1_binary_tree.cpp`)

```cpp
#include <iostream>
#include <windows.h>
#include <queue>

using namespace std;

// Узел бинарного дерева
struct Node {
    int data;
    Node* left;
    Node* right;
    Node(int val) : data(val), left(nullptr), right(nullptr) {}
};

// Бинарное дерево с рекурсивными обходами
class BinaryTree {
private:
    Node* root;

    // Прямой обход: корень -> левое -> правое, O(n)
    void preOrder(Node* node) const {
        if (node == nullptr) return;
        cout << node->data << " ";
        preOrder(node->left);
        preOrder(node->right);
    }

    // Симметричный обход: левое -> корень -> правое, O(n)
    void inOrder(Node* node) const {
        if (node == nullptr) return;
        inOrder(node->left);
        cout << node->data << " ";
        inOrder(node->right);
    }

    // Обратный обход: левое -> правое -> корень, O(n)
    void postOrder(Node* node) const {
        if (node == nullptr) return;
        postOrder(node->left);
        postOrder(node->right);
        cout << node->data << " ";
    }

    // Дополнительное задание варианта 1: количество узлов, O(n)
    int countNodes(Node* node) const {
        if (node == nullptr) return 0;                            // пустое поддерево
        return 1 + countNodes(node->left) + countNodes(node->right); // сам узел + оба поддерева
    }

    // Освобождение памяти обратным обходом: сначала потомки, потом узел, O(n)
    void destroy(Node* node) {
        if (node == nullptr) return;
        destroy(node->left);
        destroy(node->right);
        delete node;
    }

public:
    BinaryTree() : root(nullptr) {}

    ~BinaryTree() { destroy(root); }

    // Копирование запрещено, чтобы два объекта не удаляли одни и те же узлы
    BinaryTree(const BinaryTree&) = delete;
    BinaryTree& operator=(const BinaryTree&) = delete;

    /* Построение дерева из методички:
               10
              /  \
             5    15
            / \     \
           3   7     20
              /     /
             6     18
    */
    void buildSample() {
        destroy(root);
        root = new Node(10);
        root->left = new Node(5);
        root->right = new Node(15);
        root->left->left = new Node(3);
        root->left->right = new Node(7);
        root->right->right = new Node(20);
        root->left->right->left = new Node(6);
        root->right->right->left = new Node(18);
    }

    // Дерево-цепочка (вырожденное): каждый узел имеет только правого потомка
    void buildChain(int n) {
        destroy(root);
        root = nullptr;
        Node* last = nullptr;
        for (int i = 1; i <= n; i++) {
            Node* node = new Node(i);
            if (last == nullptr) root = node;
            else last->right = node;
            last = node;
        }
    }

    bool isEmpty() const { return root == nullptr; }

    void preOrder() const {
        if (isEmpty()) cout << "(дерево пустое)";
        preOrder(root);
        cout << endl;
    }

    void inOrder() const {
        if (isEmpty()) cout << "(дерево пустое)";
        inOrder(root);
        cout << endl;
    }

    void postOrder() const {
        if (isEmpty()) cout << "(дерево пустое)";
        postOrder(root);
        cout << endl;
    }

    // Уровневый обход (в ширину) с очередью, O(n)
    void levelOrder() const {
        if (isEmpty()) {
            cout << "(дерево пустое)" << endl;
            return;
        }
        queue<Node*> q;
        q.push(root);
        while (!q.empty()) {
            Node* current = q.front();
            q.pop();
            cout << current->data << " ";
            if (current->left) q.push(current->left);
            if (current->right) q.push(current->right);
        }
        cout << endl;
    }

    int countNodes() const { return countNodes(root); }
};

// Вывод всех обходов и количества узлов для дерева
void showTree(const BinaryTree& tree) {
    cout << "Прямой (pre-order):       ";
    tree.preOrder();
    cout << "Симметричный (in-order):  ";
    tree.inOrder();
    cout << "Обратный (post-order):    ";
    tree.postOrder();
    cout << "Уровневый (level-order):  ";
    tree.levelOrder();
    cout << "Количество узлов: " << tree.countNodes() << endl;
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows

    BinaryTree tree;

    cout << "=== Дерево из методички ===" << endl;
    cout << "        10" << endl;
    cout << "       /  \\" << endl;
    cout << "      5    15" << endl;
    cout << "     / \\     \\" << endl;
    cout << "    3   7     20" << endl;
    cout << "       /     /" << endl;
    cout << "      6     18" << endl << endl;
    tree.buildSample();
    showTree(tree);

    cout << "\n=== Вырожденное дерево (цепочка 1 -> 2 -> 3 -> 4 -> 5) ===" << endl;
    tree.buildChain(5);
    showTree(tree);

    cout << "\n=== Пустое дерево ===" << endl;
    BinaryTree empty;
    showTree(empty);

    return 0;
}
```

### Часть 2. Бинарное дерево поиска (`part2_bst.cpp`)

Для обоих классов деревьев копирующий конструктор и оператор присваивания запрещены (`= delete`), чтобы исключить двойное удаление узлов при случайном копировании объекта.

```cpp
#include <iostream>
#include <windows.h>
#include <string>

using namespace std;

// Узел бинарного дерева поиска
struct Node {
    int data;
    Node* left;
    Node* right;
    Node(int val) : data(val), left(nullptr), right(nullptr) {}
};

// Бинарное дерево поиска: слева ключи меньше узла, справа больше
class BST {
private:
    Node* root;

    // Рекурсивная вставка, O(h), где h - высота дерева. Дубликаты не вставляются
    Node* insert(Node* node, int key) {
        if (node == nullptr) return new Node(key);
        if (key < node->data) node->left = insert(node->left, key);
        else if (key > node->data) node->right = insert(node->right, key);
        return node;
    }

    // Рекурсивный поиск, O(h)
    Node* search(Node* node, int key) const {
        if (node == nullptr || node->data == key) return node;
        if (key < node->data) return search(node->left, key);
        return search(node->right, key);
    }

    // Минимум поддерева - самый левый узел, O(h)
    Node* findMin(Node* node) const {
        while (node->left != nullptr) node = node->left;
        return node;
    }

    // Дополнительное задание варианта 1: удаление узла (все три случая), O(h)
    Node* remove(Node* node, int key) {
        if (node == nullptr) return nullptr; // ключ не найден

        if (key < node->data) {
            node->left = remove(node->left, key);
        } else if (key > node->data) {
            node->right = remove(node->right, key);
        } else {
            // Случай 1: лист - просто удаляем
            if (node->left == nullptr && node->right == nullptr) {
                delete node;
                return nullptr;
            }
            // Случай 2: один потомок - поднимаем его на место удаляемого узла
            if (node->left == nullptr) {
                Node* temp = node->right;
                delete node;
                return temp;
            }
            if (node->right == nullptr) {
                Node* temp = node->left;
                delete node;
                return temp;
            }
            // Случай 3: два потомка - берем минимум правого поддерева (преемника),
            // копируем его значение в узел и удаляем преемника из правого поддерева
            Node* successor = findMin(node->right);
            node->data = successor->data;
            node->right = remove(node->right, successor->data);
        }
        return node;
    }

    // Симметричный обход дает ключи в порядке возрастания, O(n)
    void inOrder(Node* node) const {
        if (node == nullptr) return;
        inOrder(node->left);
        cout << node->data << " ";
        inOrder(node->right);
    }

    // Высота: число узлов на самом длинном пути от корня до листа, O(n)
    int height(Node* node) const {
        if (node == nullptr) return 0;
        int lh = height(node->left);
        int rh = height(node->right);
        return 1 + (lh > rh ? lh : rh);
    }

    // Вывод дерева "лежа на боку": правое поддерево сверху, корень слева, O(n)
    void printTree(Node* node, int depth) const {
        if (node == nullptr) return;
        printTree(node->right, depth + 1);
        cout << string(depth * 5, ' ') << node->data << endl;
        printTree(node->left, depth + 1);
    }

    void destroy(Node* node) {
        if (node == nullptr) return;
        destroy(node->left);
        destroy(node->right);
        delete node;
    }

public:
    BST() : root(nullptr) {}

    ~BST() { destroy(root); }

    BST(const BST&) = delete;
    BST& operator=(const BST&) = delete;

    void insert(int key) { root = insert(root, key); }

    bool search(int key) const { return search(root, key) != nullptr; }

    // Возвращает true, если ключ был в дереве и удален
    bool remove(int key) {
        if (!search(key)) return false;
        root = remove(root, key);
        return true;
    }

    bool isEmpty() const { return root == nullptr; }

    int getHeight() const { return height(root); }

    void print() const {
        if (isEmpty()) cout << "(дерево пустое)";
        inOrder(root);
        cout << endl;
    }

    void printTree() const {
        if (isEmpty()) {
            cout << "(дерево пустое)" << endl;
            return;
        }
        printTree(root, 0);
    }
};

// Удаление с выводом результата и нового состояния дерева
void removeAndShow(BST& tree, int key, const string& comment) {
    cout << "\nremove(" << key << ") - " << comment << ": "
         << (tree.remove(key) ? "удален" : "не найден") << endl;
    cout << "in-order: ";
    tree.print();
    tree.printTree();
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows

    BST tree;
    int keys[] = {50, 30, 70, 20, 40, 60, 80, 35, 45, 65};
    cout << "Вставка: ";
    for (int k : keys) {
        cout << k << " ";
        tree.insert(k);
    }
    cout << endl;

    tree.insert(40); // повторная вставка дубликата ничего не меняет

    cout << "in-order: ";
    tree.print();
    cout << "Высота: " << tree.getHeight() << endl;
    cout << "Дерево (повернуто на 90 градусов, корень слева):" << endl;
    tree.printTree();

    // Поиск существующих и отсутствующих ключей
    cout << "\nПоиск:" << endl;
    int queries[] = {45, 65, 50, 10, 100};
    for (int q : queries) {
        cout << "search(" << q << "): " << (tree.search(q) ? "найден" : "не найден") << endl;
    }

    // Удаление: все три случая + отсутствующий ключ + корень
    removeAndShow(tree, 20, "лист");
    removeAndShow(tree, 60, "один потомок (65)");
    removeAndShow(tree, 40, "два потомка (35 и 45), преемник 45");
    removeAndShow(tree, 50, "корень с двумя потомками, преемник 65");
    removeAndShow(tree, 99, "ключа нет в дереве");

    // Удаляем все оставшиеся элементы и проверяем пустое дерево
    int rest[] = {30, 35, 45, 65, 70, 80};
    for (int k : rest) tree.remove(k);
    cout << "\nПосле удаления всех элементов: ";
    tree.print();
    cout << "Высота пустого дерева: " << tree.getHeight() << endl;
    cout << "remove(5) из пустого дерева: " << (tree.remove(5) ? "удален" : "не найден") << endl;

    return 0;
}
```

### Часть 3. Применение BST (`part3_bst_app.cpp`)

```cpp
#include <iostream>
#include <windows.h>
#include <string>
#include <cstdlib>
#include <ctime>
#include <limits>
#include <stdexcept>

using namespace std;

struct Node {
    int data;
    Node* left;
    Node* right;
    Node(int val) : data(val), left(nullptr), right(nullptr) {}
};

// Бинарное дерево поиска для демонстрационной программы
class BST {
private:
    Node* root;
    int count;

    // Вставка, O(h). Возвращает корень поддерева; inserted = true, если ключа еще не было
    Node* insert(Node* node, int key, bool& inserted) {
        if (node == nullptr) {
            inserted = true;
            return new Node(key);
        }
        if (key < node->data) node->left = insert(node->left, key, inserted);
        else if (key > node->data) node->right = insert(node->right, key, inserted);
        return node;
    }

    Node* findMin(Node* node) const {
        while (node->left != nullptr) node = node->left;
        return node;
    }

    // Удаление (лист / один потомок / два потомка), O(h)
    Node* remove(Node* node, int key, bool& removed) {
        if (node == nullptr) return nullptr;

        if (key < node->data) {
            node->left = remove(node->left, key, removed);
        } else if (key > node->data) {
            node->right = remove(node->right, key, removed);
        } else {
            if (node->left == nullptr || node->right == nullptr) {
                // Лист или один потомок: на место узла встает единственный потомок (или nullptr)
                Node* child = (node->left != nullptr) ? node->left : node->right;
                delete node;
                removed = true;
                return child;
            }
            // Два потомка: заменяем значением преемника и удаляем преемника
            Node* successor = findMin(node->right);
            node->data = successor->data;
            node->right = remove(node->right, successor->data, removed);
        }
        return node;
    }

    void inOrder(Node* node) const {
        if (node == nullptr) return;
        inOrder(node->left);
        cout << node->data << " ";
        inOrder(node->right);
    }

    int height(Node* node) const {
        if (node == nullptr) return 0;
        int lh = height(node->left);
        int rh = height(node->right);
        return 1 + (lh > rh ? lh : rh);
    }

    void printTree(Node* node, int depth) const {
        if (node == nullptr) return;
        printTree(node->right, depth + 1);
        cout << string(depth * 5, ' ') << node->data << endl;
        printTree(node->left, depth + 1);
    }

    void destroy(Node* node) {
        if (node == nullptr) return;
        destroy(node->left);
        destroy(node->right);
        delete node;
    }

public:
    BST() : root(nullptr), count(0) {}

    ~BST() { destroy(root); }

    BST(const BST&) = delete;
    BST& operator=(const BST&) = delete;

    // true, если ключ добавлен (дубликаты пропускаются)
    bool insert(int key) {
        bool inserted = false;
        root = insert(root, key, inserted);
        if (inserted) count++;
        return inserted;
    }

    bool remove(int key) {
        bool removed = false;
        root = remove(root, key, removed);
        if (removed) count--;
        return removed;
    }

    // Минимум - самый левый узел, O(h)
    int getMin() const {
        if (root == nullptr) throw underflow_error("Дерево пустое!");
        return findMin(root)->data;
    }

    // Максимум - самый правый узел, O(h)
    int getMax() const {
        if (root == nullptr) throw underflow_error("Дерево пустое!");
        Node* node = root;
        while (node->right != nullptr) node = node->right;
        return node->data;
    }

    int getHeight() const { return height(root); }
    int size() const { return count; }
    bool isEmpty() const { return root == nullptr; }

    void print() const {
        if (isEmpty()) cout << "(дерево пустое)";
        inOrder(root);
        cout << endl;
    }

    void printTree() const {
        if (isEmpty()) {
            cout << "(дерево пустое)" << endl;
            return;
        }
        printTree(root, 0);
    }
};

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows

    srand((unsigned)time(nullptr)); // при каждом запуске новый набор чисел

    // 1. Создаем BST из 20 различных случайных чисел от 1 до 99
    const int N = 20;
    BST tree;
    cout << "Случайные числа (порядок вставки): ";
    while (tree.size() < N) {
        int x = rand() % 99 + 1;
        if (tree.insert(x)) { // повторы пропускаем, чтобы в дереве было ровно N узлов
            cout << x << " ";
        }
    }
    cout << endl;

    // 2. Симметричный обход - отсортированная последовательность
    cout << "\nСимметричный обход (отсортировано): ";
    tree.print();

    // 3. Минимум и максимум
    cout << "Минимум: " << tree.getMin() << endl;
    cout << "Максимум: " << tree.getMax() << endl;

    // 4. Высота дерева
    cout << "Высота дерева: " << tree.getHeight()
         << " (у идеально сбалансированного дерева из " << N << " узлов было бы 5)" << endl;

    cout << "\nДерево (повернуто на 90 градусов, корень слева):" << endl;
    tree.printTree();

    // 5. Удаление элемента, введенного пользователем
    int key;
    cout << "\nВведите элемент для удаления: ";
    while (!(cin >> key)) {
        if (cin.eof()) {
            cout << "\nВвод не получен, удаление пропущено." << endl;
            return 0;
        }
        cin.clear();
        cin.ignore(numeric_limits<streamsize>::max(), '\n');
        cout << "Нужно ввести целое число: ";
    }

    if (tree.remove(key)) {
        cout << "Элемент " << key << " удален. Осталось узлов: " << tree.size() << endl;
    } else {
        cout << "Элемента " << key << " нет в дереве, дерево не изменилось." << endl;
    }

    cout << "\nСимметричный обход после удаления: ";
    tree.print();
    cout << "Высота дерева: " << tree.getHeight() << endl;
    cout << "\nДерево после удаления:" << endl;
    tree.printTree();

    return 0;
}
```

---

## Результаты работы

### Вывод `part1_binary_tree.exe`

```text
=== Дерево из методички ===
        10
       /  \
      5    15
     / \     \
    3   7     20
       /     /
      6     18

Прямой (pre-order):       10 5 3 7 6 15 20 18 
Симметричный (in-order):  3 5 6 7 10 15 18 20 
Обратный (post-order):    3 6 7 5 18 20 15 10 
Уровневый (level-order):  10 5 15 3 7 20 6 18 
Количество узлов: 8

=== Вырожденное дерево (цепочка 1 -> 2 -> 3 -> 4 -> 5) ===
Прямой (pre-order):       1 2 3 4 5 
Симметричный (in-order):  1 2 3 4 5 
Обратный (post-order):    5 4 3 2 1 
Уровневый (level-order):  1 2 3 4 5 
Количество узлов: 5

=== Пустое дерево ===
Прямой (pre-order):       (дерево пустое)
Симметричный (in-order):  (дерево пустое)
Обратный (post-order):    (дерево пустое)
Уровневый (level-order):  (дерево пустое)
Количество узлов: 0
```

Все четыре обхода для дерева из методички совпадают с теоретическими, `countNodes` возвращает 8. Для вырожденного дерева прямой, симметричный и уровневый обходы выдают исходный порядок `1 2 3 4 5`, а обратный обход - `5 4 3 2 1`. Пустое дерево корректно обрабатывается без обращения к `nullptr`.

### Вывод `part2_bst.exe`

```text
Вставка: 50 30 70 20 40 60 80 35 45 65 
in-order: 20 30 35 40 45 50 60 65 70 80 
Высота: 4
Дерево (повернуто на 90 градусов, корень слева):
          80
     70
               65
          60
50
               45
          40
               35
     30
          20

Поиск:
search(45): найден
search(65): найден
search(50): найден
search(10): не найден
search(100): не найден

remove(20) - лист: удален
in-order: 30 35 40 45 50 60 65 70 80 
          80
     70
               65
          60
50
               45
          40
               35
     30

remove(60) - один потомок (65): удален
in-order: 30 35 40 45 50 65 70 80 
          80
     70
          65
50
               45
          40
               35
     30

remove(40) - два потомка (35 и 45), преемник 45: удален
in-order: 30 35 45 50 65 70 80 
          80
     70
          65
50
          45
               35
     30

remove(50) - корень с двумя потомками, преемник 65: удален
in-order: 30 35 45 65 70 80 
          80
     70
65
          45
               35
     30

remove(99) - ключа нет в дереве: не найден
in-order: 30 35 45 65 70 80 
          80
     70
65
          45
               35
     30

После удаления всех элементов: (дерево пустое)
Высота пустого дерева: 0
remove(5) из пустого дерева: не найден
```

Наглядно проверены все три случая удаления в BST:

- `remove(20)` - удален лист;
- `remove(60)` - у узла был один правый потомок `65`, который поднялся на его место;
- `remove(40)` - у узла было два потомка (`35` и `45`), на место `40` перенесен преемник `45`;
- `remove(50)` - удален корень с двумя потомками, его заменил минимум правого поддерева `65`;
- `remove(99)` - отсутствующий ключ не изменил дерево;
- после удаления всех оставшихся ключей дерево корректно очистилось до пустого состояния (`высота = 0`).

### Вывод `part3_bst_app.exe`

```text
Случайные числа (порядок вставки): 87 49 6 71 35 33 2 59 7 15 56 32 80 16 81 62 52 63 10 96 



Симметричный обход (отсортировано): 2 6 7 10 15 16 32 33 35 49 52 56 59 62 63 71 80 81 87 96 

Минимум: 2

Максимум: 96

Высота дерева: 9 (у идеально сбалансированного дерева из 20 узлов было бы 5)



Дерево (повернуто на 90 градусов, корень слева):

     96

87

                    81

               80

          71

                         63

                    62

               59

                    56

                         52

     49

               35

                    33

                                   32

                                        16

                              15

                                   10

                         7

          6

               2



Введите элемент для удаления: 87
Элемент 87 удален. Осталось узлов: 19



Симметричный обход после удаления: 2 6 7 10 15 16 32 33 35 49 52 56 59 62 63 71 80 81 96 

Высота дерева: 9



Дерево после удаления:

96

                    81

               80

          71

                         63

                    62

               59

                    56

                         52

     49

               35

                    33

                                   32

                                        16

                              15

                                   10

                         7

          6

               2
```

Из 20 различных случайных чисел симметричный обход построил строго возрастающую последовательность от `2` до `96`. Высота полученного случайного BST составила `9`, тогда как у идеально сбалансированного дерева из 20 узлов высота равна `ceil(log2(21)) = 5`. При удалении корня `87` на его место встал преемник `96`, в дереве осталось `19` узлов, а отсортированный порядок в `in-order` сохранился.

---

## Анализ сложности операций

Обозначим `n` - число узлов в дереве, `h` - высоту дерева (`h = O(log n)` для сбалансированного дерева и `h = n` для вырожденного), `w` - максимальную ширину уровня.

| Структура | Операция | Средний случай | Худший случай | Доп. память | Пояснение |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `BinaryTree` | `preOrder`, `inOrder`, `postOrder` | `O(n)` | `O(n)` | `O(h)` (стек) | Посещение каждого узла ровно один раз |
| `BinaryTree` | `levelOrder` | `O(n)` | `O(n)` | `O(w)` (очередь) | На последнем уровне полного дерева до `n/2` узлов |
| `BinaryTree` | `countNodes`, `destroy` | `O(n)` | `O(n)` | `O(h)` (стек) | Полный рекурсивный обход всех узлов |
| `BST` | `insert`, `search`, `remove` | `O(log n)` | `O(n)` | `O(h)` (стек) | Спуск по одному пути от корня до листа |
| `BST` | `findMin`, `getMin`, `getMax` | `O(log n)` | `O(n)` | `O(1)` | Итеративный спуск только влево или только вправо |
| `BST` | `getHeight`, `print`, `printTree` | `O(n)` | `O(n)` | `O(h)` (стек) | Необходимо обойти все узлы дерева |

---

## Ответы на контрольные вопросы

### 1. Что такое бинарное дерево? Из каких элементов оно состоит?
Бинарное дерево - иерархическая структура данных, где у каждого узла не более двух потомков (левого и правого). Оно состоит из корня (`root` - верхнего узла), внутренних узлов (имеющих хотя бы одного потомка), листьев (узлов без потомков) и направленных связей (ребер) от родителя к потомкам.

### 2. В чём отличие бинарного дерева от бинарного дерева поиска (BST)?
В обычном бинарном дереве значения в узлах могут располагаться произвольно, поэтому поиск элемента требует полного обхода за `O(n)`. В BST для каждого узла выполняется инвариант упорядоченности: все ключи левого поддерева меньше ключа узла, а все ключи правого поддерева больше. Это позволяет отбрасывать половину поддеревьев на каждом шаге и искать в среднем за `O(log n)`.

### 3. Какие существуют виды обхода бинарного дерева? В чём их особенности?
Есть четыре основных обхода:
- прямой (`pre-order`: корень -> левое -> правое) - удобен для копирования структуры дерева;
- симметричный (`in-order`: левое -> корень -> правое) - для BST выводит ключи по возрастанию;
- обратный (`post-order`: левое -> правое -> корень) - сначала обрабатывает потомков, поэтому используется для безопасного удаления дерева в деструкторе;
- уровневый (`level-order`: по уровням сверху вниз) - реализуется через очередь и обходит дерево в ширину.

### 4. Какой обход даёт отсортированную последовательность для BST?
Симметричный обход (`in-order`). Сначала рекурсивно выводятся все меньшие элементы из левого поддерева, затем сам узел, и затем все большие элементы из правого поддерева.

### 5. Какова сложность операций поиска, вставки и удаления в BST? От чего она зависит?
Сложность равна `O(h)`, где `h` - высота дерева. В сбалансированном дереве `h = O(log n)`, и операции работают в среднем за `O(log n)`. В вырожденном дереве `h = n`, и операции деградируют до `O(n)`. Высота зависит от порядка поступления ключей и наличия балансировки.

### 6. Что происходит с BST, если вставлять элементы в отсортированном порядке?
Каждый новый элемент оказывается больше всех предыдущих (или меньше при обратном порядке) и добавляется только как правый (или левый) потомок. Дерево превращается в односвязный список высоты `n`, а поиск, вставка и удаление начинают работать за `O(n)` с риском переполнения стека при рекурсии.

### 7. Какие три случая нужно рассмотреть при удалении узла из BST?
1. Узел - лист (нет потомков): просто удалить узел и вернуть `nullptr`.
2. Узел имеет одного потомка: удалить узел и заменить его единственным потомком.
3. Узел имеет двух потомков: найти преемника (минимальный узел в правом поддереве) или предшественника (максимальный в левом), скопировать его ключ в удаляемый узел и удалить найденного преемника (у него не более одного потомка, поэтому удаление сводится к случаю 1 или 2).

### 8. Как найти наименьший элемент в BST? Наибольший?
Наименьший элемент находится в самом левом узле дерева: нужно спускаться по указателям `left`, пока `node->left != nullptr`. Наибольший элемент - самый правый узел: нужно спускаться по указателям `right`, пока `node->right != nullptr`. Оба поиска выполняются за `O(h)` по времени и `O(1)` по памяти.

### 9. Как вычислить высоту бинарного дерева рекурсивно?
Для пустого поддерева (`node == nullptr`) высота равна `0`. Для непустого узла высота равна `1 + max(height(node->left), height(node->right))`. Если считать высоту по числу ребер, базовый случай для `nullptr` возвращает `-1`.

### 10. Что такое наименьший общий предок (LCA) двух узлов в дереве?
LCA (Lowest Common Ancestor) двух узлов `u` и `v` - это самый глубокий узел дерева, который является предком обоих узлов (считая, что узел может быть предком сам себе). В BST его легко найти за `O(h)`: если оба ключа меньше текущего узла, идем влево; если оба больше - вправо; как только пути расходятся (или один из ключей совпал с текущим узлом), текущий узел и есть LCA.

### 11. Как проверить, является ли бинарное дерево BST?
Нельзя проверять только непосредственных детей `left < node < right`, потому что все элементы правого поддерева левого потомка тоже должны быть меньше корня. Правильный способ: передавать допустимый интервал `(minVal, maxVal)` в рекурсию (`minVal < node->data < maxVal`), сужая границы при спуске налево `(minVal, node->data)` и направо `(node->data, maxVal)`. Либо выполнить `in-order` обход и убедиться, что последовательность строго возрастает.

### 12. Что такое сбалансированное дерево? Почему это важно для производительности?
Сбалансированное дерево - дерево, высота которого поддерживается на уровне `O(log n)` (например, в АВЛ-дереве высоты левого и правого поддеревьев каждого узла различаются не более чем на 1). Это гарантирует логарифмическое время поиска, вставки и удаления в худшем случае, а не только в среднем на случайных данных.

### 13. Как преобразовать несбалансированное BST в сбалансированное?
Выполнить `in-order` обход и сохранить все ключи в отсортированный массив за `O(n)`. Затем рекурсивно построить новое дерево методом "разделяй и властвуй": взять средний элемент `mid` как корень, из левой половины `[left, mid - 1]` построить левое поддерево, а из правой `[mid + 1, right]` - правое. Получится дерево минимальной высоты `ceil(log2(n + 1))` за `O(n)` времени.

### 14. Как восстановить дерево по массиву обхода (in-order + pre-order)?
Первый элемент `pre-order` всегда является корнем текущего поддерева. Найдя этот корень в массиве `in-order`, мы разбиваем `in-order` на две части: все элементы слева от корня образуют левое поддерево, все справа - правое. Зная размер левого поддерева, мы разделяем оставшуюся часть `pre-order` и рекурсивно строим оба поддерева (предполагая, что ключи уникальны).

### 15. Как реализовать итеративный (не рекурсивный) обход бинарного дерева?
Для обхода в ширину (`level-order`) используется очередь: в нее кладется корень, затем на каждом шаге извлекается узел и добавляются его непустые потомки. Для обходов в глубину (`pre-order`, `in-order`, `post-order`) рекурсию заменяют явным стеком `std::stack<Node*>`: например, для `in-order` спускаются по `left`, складывая узлы в стек, затем достают узел, печатают его и переходят к `right`.

---

## Выводы

В ходе лабораторной работы реализовано бинарное дерево с прямым, симметричным, обратным и уровневым обходами и подсчетом узлов (задание варианта 1), проверенное на дереве из методички, вырожденной цепочке и пустом дереве. Реализовано бинарное дерево поиска (BST) с операциями вставки, поиска, подсчета высоты, визуализацией структуры в консоли и удалением узлов во всех трех случаях (лист, один потомок, два потомка), а также освобождением всей памяти в деструкторе. На тестовой выборке из 20 случайных чисел подтверждено, что симметричный обход BST дает отсортированную последовательность, а высота случайного дерева (9) больше минимально возможной для сбалансированного дерева (5).
