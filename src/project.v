// SPDX-License-Identifier: Apache-2.0
// Eight-bit loadable counter for one Tiny Tapeout SKY130 tile.
`default_nettype none

module tt_um_mastanshaik_cmyk_counter (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);

    wire run  = uio_in[0];
    wire load = uio_in[1];
    wire down = uio_in[2];

    reg [7:0] count;
    reg       wrap;

    // Reset is sampled only at a rising edge, even when the tile is disabled.
    always @(posedge clk) begin
        if (!rst_n) begin
            count <= 8'h00;
            wrap  <= 1'b0;
        end else begin
            // A load or pause after a wrap must clear the event flag.
            wrap <= 1'b0;
            if (ena && load) begin
                count <= ui_in;
            end else if (ena && run) begin
                // Nonblocking assignments compare the pre-edge count.
                count <= down ? count - 8'd1 : count + 8'd1;
                wrap  <= down ? (count == 8'h00) : (count == 8'hFF);
            end
        end
    end

    assign uo_out  = count;
    assign uio_oe  = 8'b1100_0000;
    assign uio_out = {wrap, (count == 8'h00), 6'b0};

    // UIO 3..5 are spare inputs. UIO 6..7 are driven by this design.
    wire _unused = &{uio_in[7:3], 1'b0};
endmodule

`default_nettype wire
