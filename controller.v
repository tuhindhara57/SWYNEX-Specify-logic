// Optional Verilog view of the same logic (combinational, active-high reset priority)
module controller(input reset, input enable, input input_a, input input_b, output y);
  assign y = ~reset & enable & input_a & input_b;
endmodule
