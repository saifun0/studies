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
