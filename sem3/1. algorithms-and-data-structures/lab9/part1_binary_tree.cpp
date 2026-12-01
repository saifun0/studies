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
