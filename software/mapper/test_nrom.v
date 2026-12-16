module test_nrom;
    reg active=0, is32=0, ram=0, vertical=0, m2=1, rnw=1, romsel=0, nr=0, nw=1;
    reg [14:0] ca=15'h4abc;
    reg [13:0] pa=14'h0112;
    wire [14:0] prg;
    wire [12:0] chr;
    wire pread, cread, cwrite, a10, nce, cdrive;
    nrom_decode dut(active,is32,ram,vertical,ca,m2,rnw,romsel,pa,nr,nw,
                    prg,pread,chr,cread,cwrite,a10,nce,cdrive);
    initial begin
        #1;
        if (pread || cread || cwrite || cdrive) $fatal(1,"inactive drives a bus");
        active=1;
        #1;
        if (prg!==15'h0abc || !pread || !cread || chr!==13'h0112) $fatal(1,"NROM-128");
        is32=1; rnw=0; nr=1; nw=0;
        #1;
        if (prg!==15'h4abc || pread || cwrite || cread) $fatal(1,"NROM-256 or ROM write");
        ram=1;
        #1;
        if (!cwrite || cread) $fatal(1,"CHR RAM");
        nr=0;
        #1;
        if (cread || cwrite) $fatal(1,"simultaneous read/write");
        pa=14'h2400;
        #1;
        if (a10 || nce || cwrite || cread || !cdrive) $fatal(1,"horizontal");
        vertical=1;
        #1;
        if (!a10) $fatal(1,"vertical");
        romsel=1; rnw=1;
        #1;
        if (pread) $fatal(1,"PRG select");
        $display("NROM decode checks passed");
        $finish;
    end
endmodule
