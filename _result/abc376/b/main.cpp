#include <bits/stdc++.h>
using namespace std;

// 数字が1つずつ増えていく関係から、from to ng の3つの場合分けで実装できそう
// 場合分けをうまく考える必要ある？
// 円ではなく一旦線として考えるとわかりやすいかも？
// N = 8, from = 2, to = 5, ng = 3のとき、
// 通れない経路が、2->3->4->5 (to - from)
// 通れる経路が、2->1->8->7->6->5 (N - (to - from))
// この場合、 to from の大小関係に気をつける必要があるから、min max か abs
// を使ってうまく工夫する必要ある？ 移動回数を求めればいいから、from to を常に
// from <= to となるように swap しても問題ないのか

int count_move(int n, int from, int to, int ng) {
  if (from > to) {
    swap(from, to);
  }
  if (from < ng && ng < to) {
    return n - (to - from);
  }
  return to - from;
}

int main() {
  int n, q;
  cin >> n >> q;

  int l = 1, r = 2;

  int ans = 0;
  for (int i = 0; i < q; i++) {
    char h;
    int t;
    cin >> h >> t;
    if (h == 'L') {
      ans += count_move(n, l, t, r);
      l = t;
    } else {
      ans += count_move(n, r, t, l);
      r = t;
    }
  }

  cout << ans << endl;
}
