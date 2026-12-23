#include <stdio.h>

int square(int x){ return x * x;}

int fact(int n){
    if(n <= 1) return 1;
    return n * fact(n-1);
}

int *make(void) { return 0; }

int main(){
    printf("%d\n", square(fact(4)));
    return 0;
}

