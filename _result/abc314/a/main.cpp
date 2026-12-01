#include <bits/stdc++.h>
using namespace std;

int main() {
  string pi =
      "3."
      "141592653589793238462643383279502884197169399375105820974944592307816406"
      "2862089986280348253421170679";

  int N;
  cin >> N;
  for (int i = 0; i < N + 2; i++) {
    cout << pi[i];
  }
}
