// Mapper 0 logic. The external interface places cartridge outputs in high impedance when inactive.
module nrom_decode (
    input wire active, prg_is_32k, chr_is_ram, vertical_mirroring,
    input wire [14:0] cpu_address,
    input wire cpu_m2, cpu_r_nw, romsel_n,
    input wire [13:0] ppu_address,
    input wire ppu_rd_n, ppu_wr_n,
    output wire [14:0] prg_addr,
    output wire prg_read,
    output wire [12:0] chr_addr,
    output wire chr_read, chr_write, ciram_a10, ciram_ce_n, ciram_drive
);
    wire pattern = active && !ppu_address[13];
    assign prg_addr = {prg_is_32k && cpu_address[14], cpu_address[13:0]};
    assign prg_read = active && !romsel_n && cpu_m2 && cpu_r_nw;
    assign chr_addr = ppu_address[12:0];
    assign chr_read = pattern && !ppu_rd_n && ppu_wr_n;
    assign chr_write = pattern && chr_is_ram && ppu_rd_n && !ppu_wr_n;
    assign ciram_a10 = vertical_mirroring ? ppu_address[10] : ppu_address[11];
    assign ciram_ce_n = !ppu_address[13];
    assign ciram_drive = active;
endmodule
