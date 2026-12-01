#include <iostream>
#include <windows.h>
#include <stdexcept>
#include <chrono>

using namespace std;
using namespace chrono;

long long fibCalls = 0; // счетчик вызовов рекурсивного Фибоначчи

// Задача 1: факториал рекурсивно, время O(n), глубина стека O(n)
long long factorial(int n) {
    if (n < 0) {
        throw invalid_argument("Факториал отрицательного числа не определен!");
    }
    if (n <= 1) return 1;            // базовый случай
    return n * factorial(n - 1);     // шаг рекурсии
}

// Факториал итеративно, время O(n), память O(1)
long long factorialIter(int n) {
    if (n < 0) {
        throw invalid_argument("Факториал отрицательного числа не определен!");
    }
    long long result = 1;
    for (int i = 2; i <= n; i++) {
        result *= i;
    }
    return result;
}

// Задача 2: числа Фибоначчи рекурсивно, время O(2^n), глубина стека O(n)
long long fibRecursive(int n) {
    fibCalls++;
    if (n <= 1) return n;                              // базовый случай: F(0) = 0, F(1) = 1
    return fibRecursive(n - 1) + fibRecursive(n - 2);  // шаг рекурсии
}

// Числа Фибоначчи итеративно, время O(n), память O(1)
long long fibIterative(int n) {
    if (n <= 1) return n;
    long long a = 0, b = 1;
    for (int i = 2; i <= n; i++) {
        long long c = a + b;
        a = b;
        b = c;
    }
    return b;
}

// Задача 3: сумма цифр числа рекурсивно, время O(d), где d - количество цифр
int digitSum(long long n) {
    if (n < 0) n = -n;                    // знак на сумму цифр не влияет
    if (n < 10) return (int)n;            // базовый случай: одна цифра
    return (int)(n % 10) + digitSum(n / 10); // последняя цифра + сумма остальных
}

// Задача 4: степень a^n простой рекурсией, время O(n)
double power(double a, int n) {
    if (n < 0) return 1.0 / power(a, -n); // a^(-n) = 1 / a^n
    if (n == 0) return 1.0;               // базовый случай
    return a * power(a, n - 1);           // a^n = a * a^(n-1)
}

// Быстрое возведение в степень (деление показателя пополам), время O(log n)
double fastPower(double a, int n) {
    if (n < 0) return 1.0 / fastPower(a, -n);
    if (n == 0) return 1.0;
    double half = fastPower(a, n / 2);
    if (n % 2 == 0) return half * half;   // a^n = (a^(n/2))^2
    return a * half * half;               // для нечетного n остается один множитель a
}

int main() {
    SetConsoleOutputCP(CP_UTF8); // включаем UTF-8 в консоли Windows

    // Задача 1. Факториал
    cout << "=== Задача 1. Факториал ===" << endl;
    int factTests[] = {0, 1, 5, 10, 20};
    for (int n : factTests) {
        cout << n << "! = " << factorial(n)
             << " (итеративно: " << factorialIter(n) << ")" << endl;
    }
    try {
        factorial(-3);
    } catch (const exception& e) {
        cout << "Ошибка для n = -3: " << e.what() << endl;
    }

    // Задача 2. Числа Фибоначчи
    cout << "\n=== Задача 2. Числа Фибоначчи ===" << endl;
    cout << "Первые 15 чисел: ";
    for (int i = 0; i < 15; i++) {
        cout << fibRecursive(i) << " ";
    }
    cout << endl;

    // Сравнение рекурсивной и итеративной версий по времени и числу вызовов
    cout << "\nСравнение рекурсии и итерации:" << endl;
    int fibTests[] = {10, 20, 30, 35};
    for (int n : fibTests) {
        fibCalls = 0;
        auto start = high_resolution_clock::now();
        long long r1 = fibRecursive(n);
        auto end = high_resolution_clock::now();
        long long recTime = duration_cast<microseconds>(end - start).count();

        start = high_resolution_clock::now();
        long long r2 = fibIterative(n);
        end = high_resolution_clock::now();
        long long iterTime = duration_cast<microseconds>(end - start).count();

        cout << "F(" << n << ") = " << r1
             << " | рекурсия: " << recTime << " мкс, вызовов: " << fibCalls
             << " | итерация: " << iterTime << " мкс, результат " << r2 << endl;
    }

    // Задача 3. Сумма цифр числа
    cout << "\n=== Задача 3. Сумма цифр числа ===" << endl;
    long long digitTests[] = {0, 7, 12345, 9876543210LL, -305};
    for (long long x : digitTests) {
        cout << "Сумма цифр " << x << " = " << digitSum(x) << endl;
    }

    // Задача 4. Степень числа
    cout << "\n=== Задача 4. Степень числа (a^n) ===" << endl;
    cout << "2^10 = " << power(2, 10) << " (быстро: " << fastPower(2, 10) << ")" << endl;
    cout << "3^5 = " << power(3, 5) << " (быстро: " << fastPower(3, 5) << ")" << endl;
    cout << "1.5^3 = " << power(1.5, 3) << " (быстро: " << fastPower(1.5, 3) << ")" << endl;
    cout << "2^-3 = " << power(2, -3) << " (быстро: " << fastPower(2, -3) << ")" << endl;
    cout << "7^0 = " << power(7, 0) << " (быстро: " << fastPower(7, 0) << ")" << endl;

    return 0;
}
