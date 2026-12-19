## How it works

This 8-bit counter can hold a value, load any byte or move one step in either direction. For example, load 254 and count upwards twice. The outputs show 255, then 0. Both ZERO and WRAP go high on the second step. Pause for another clock and only ZERO stays high.

The circuit samples controls on the rising edge of clk. Pull rst_n low across at least one rising edge to initialise the count and clear WRAP. With rst_n high and the project enabled, LOAD takes priority over RUN. If both are low the count holds.

- UI 0 through 7 set the load value, with UI 0 as the least significant bit.
- UO 0 through 7 show the unsigned count in the same bit order.
- UIO 0 is RUN. UIO 1 is LOAD. UIO 2 is DOWN. Leave UIO 3 through 5 unused.
- UIO 6 is ZERO. It is high whenever the count is zero.
- UIO 7 is WRAP. It marks a step from 255 to 0 or from 0 to 255. Each crossing produces a high flag for the resulting cycle. Loading zero does not count as a crossing.

## How to test

Select the project and use a slow or single-step clock to observe each change. Configure UIO 0 through 5 as inputs to the chip. Leave UIO 6 and 7 free for the chip to drive. Keep each control stable around the rising edge.

1. Hold rst_n low for a rising edge, then return it high. Check for count 0 and ZERO high.
2. Set UI to 254 (hex FE) and set LOAD high. Clock once, then lower LOAD.
3. Set RUN high and DOWN low. Clock twice. Look for 255 followed by 0 with WRAP high.
4. Lower RUN and clock once. The count stays at 0 and WRAP clears.
5. Raise RUN and DOWN. Clock once to reach 255 with WRAP high and ZERO low.

## External hardware

No external peripherals are required. Use the demo board inputs and outputs, or a logic analyser for the count and flags. The reference simulation uses a 1 MHz clock.
