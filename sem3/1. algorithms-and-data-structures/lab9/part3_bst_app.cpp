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
