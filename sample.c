#include <stdio.h>

int sqaure(int x){ return x * x;}

int fact(int n){
    if(n <= 1) return 1;
    return n * fact(n-1);
}

int main(){
    printf("%d\n", sqaure(fact(4)));
    return 0;
}

