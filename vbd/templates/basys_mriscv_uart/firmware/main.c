#include <sleep.h> // untuk delay sederhana (usleep atau sleep)
#include <xil_printf.h>

int main() {
  int counter = 0;
  xil_printf("Starting UART counter...\n\r");
  while (1) {
    xil_printf("Counter: %d\n\r", counter);
    counter++;
    // Delay sekitar 1 detik
    usleep(1000000); // microsecond, 1 detik = 1,000,000
  }
  return 0;
}
