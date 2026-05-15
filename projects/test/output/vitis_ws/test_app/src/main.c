#include <sleep.h> // untuk delay sederhana (usleep atau sleep)
#include <xil_printf.h>

int main() {
  int counter = 0;
  xil_printf("Starting UART counter...\n\r");
  while (1) {
    xil_printf("Counter: %d\n\r", counter);
    counter++;
    usleep(1000000);
  }
  return 0;
}
