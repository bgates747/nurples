// Executes only the linked MOSlet. FatFS, MOS variables, console and game entry
// are explicit test doubles. No full-machine emulator or hardware is used.
use ez80::{Cpu, Machine, Reg16};
use std::{collections::HashMap, env, fs, path::Path};
const IDS: [&str; 6] = ["U1024", "U256", "U512", "A512", "A256", "SYNC"];
const ARMED: &str = "/NURPTEST/ARMED.TAG";
const DONE: &str = "/NURPTEST/DONE.TAG";
struct Ram(Vec<u8>);
impl Machine for Ram {
    fn peek(&self, a: u32) -> u8 { self.0[a as usize] }
    fn poke(&mut self, a: u32, v: u8) { self.0[a as usize] = v; }
    fn use_cycles(&self, _: i32) {}
    fn port_in(&mut self, _: u16) -> u8 { panic!("unexpected port read") }
    fn port_out(&mut self, _: u16, _: u8) { panic!("unexpected port write") }
}
impl Ram {
    fn string(&self, a: usize) -> String {
        String::from_utf8(self.0[a..].iter().take_while(|&&b| b != 0).copied().collect()).unwrap()
    }
    fn put(&mut self, a: usize, bytes: &[u8]) {
        self.0[a..a+bytes.len()].copy_from_slice(bytes);
    }
}
#[derive(Clone, Copy, PartialEq)]
enum Mode { Save, CrashBeforeSave, CrashAfterSave, NoReport, Partial, BadFlags, BadTicks, WrongOffset, ShortRead }
struct Rig {
    runner: Vec<u8>, card: HashMap<String, Vec<u8>>, reports: HashMap<String, Vec<u8>>,
    guard: bool, runs: Vec<String>,
}
impl Rig {
    fn new(sd: &Path, gold: &Path) -> Self {
        let mut card = HashMap::new();
        card.insert(ARMED.into(), vec![]);
        let mut reports = HashMap::new();
        for id in IDS {
            let dir = format!("/NURPTEST/{id}");
            let prog = format!("{dir}/nurples.bin");
            card.insert(prog.clone(), fs::read(sd.join(&prog[1..])).unwrap());
            reports.insert(dir, fs::read(gold.join(id.to_lowercase()).join("DEADLINE.BIN")).unwrap());
        }
        Self {runner:fs::read(sd.join("mos/NURPTEST.bin")).unwrap(), card, reports,
              guard:false, runs:vec![]}
    }
    fn boot(&mut self, mode: Mode) -> String { self.guard=false; self.invoke(mode) }
    fn invoke(&mut self, mode: Mode) -> String {
        let mut m=Ram(vec![0; 1<<20]);
        let mut c=Cpu::new_ez80();
        c.state.reg.adl=true;
        c.state.reg.set24(Reg16::SP, 0xaff00);
        m.put(0xb0000, &self.runner);
        m._poke24(0xaff00, 0x12345);
        c.state.set_pc(0xb0000);
        let mut cwd="/original".to_string();
        let mut opened:Option<String>=None;
        let mut output=String::new();
        for _ in 0..6_000_000 {
            let pc=c.state.pc();
            if pc==0x12345 {
                assert!(opened.is_none()); assert_eq!(cwd, "/original");
                assert_eq!(c.state.reg.get24(Reg16::HL), u32::from(output.contains("stopped:")));
                return output;
            }
            if pc==0x40000 {
                assert!(opened.is_none());
                assert!(self.card.contains_key(&format!("{cwd}/ATTEMPT.TAG")));
                let orig=format!("/NURPTEST/{}",cwd.rsplit('/').next().unwrap());
                let prog=&self.card[&format!("{orig}/nurples.bin")];
                assert_eq!(&m.0[0x40000..0x40000+prog.len()], prog);
                assert_eq!(m.string(c.state.reg.get24(Reg16::HL) as usize), "");
                self.runs.push(cwd.clone());
                if mode==Mode::CrashBeforeSave {return output}
                if mode!=Mode::NoReport {
                    let mut data=self.reports[&orig].clone();
                    match mode {
                        Mode::BadFlags=>data[36]|=8, Mode::BadTicks=>data[7]^=1,
                        Mode::WrongOffset=>data[4]^=1, Mode::Partial=>data.truncate(100),
                        _=>()
                    }
                    assert!(self.card.insert(format!("{cwd}/DEADLINE.BIN"), data).is_none());
                }
                if mode==Mode::CrashAfterSave {return output}
                m.poke(pc,0xc9);
                c.fast_execute_instruction(&mut m);
                continue;
            }
            let op=m.peek(pc+1);
            if m.peek(pc)!=0x5b || ![0xcf,0xd7,0xdf].contains(&op) {
                c.fast_execute_instruction(&mut m); continue
            }
            let hl=c.state.reg.get24(Reg16::HL) as usize;
            let de=c.state.reg.get24(Reg16::DE) as usize;
            let bc=c.state.reg.get24(Reg16::BC) as usize;
            let a=c.state.reg.a();
            let resolve=|s:String| if s.starts_with('/') {s} else {format!("{cwd}/{s}")};
            match op {
                0xd7=>output.push(char::from(a)),
                0xdf=>{assert_eq!((a,bc),(0,0)); output+=&m.string(hl)},
                _=>{
                    let status = match a {
                        0x30|0x31=>{
                            assert_eq!(m.string(hl),"!Nurples$C8Once");
                            c.state.reg.set24(Reg16::IY,hl as u32);
                            if a==0x30 { assert_eq!(bc&255,1); self.guard=true; 0 }
                            else if self.guard {0} else {6}
                        }
                        0x9e=>{m.put(hl,cwd.as_bytes());m.poke((hl+cwd.len()) as u32,0);0}
                        0x03=>{cwd=resolve(m.string(hl));0}
                        0x96=>{
                            if let Some(data)=self.card.get(&resolve(m.string(de))) {
                                m.put(hl,&(data.len() as u32).to_le_bytes());m.poke((hl+8) as u32,0x20);0
                            } else {4}
                        }
                        0x80=>{
                            let p=resolve(m.string(de)); assert!(opened.is_none());
                            if bc&255==6 {
                                assert!(p.ends_with("/ATTEMPT.TAG") || p.ends_with("/RETURN.TAG"));
                                assert!(self.card.insert(p.clone(),vec![]).is_none());
                            } else {assert_eq!(bc&255,1);assert!(self.card.contains_key(&p))}
                            opened=Some(p);0
                        }
                        0x81=>{assert!(opened.take().is_some());0}
                        0x82=>{
                            let bytes=&self.card[opened.as_ref().unwrap()];
                            assert_eq!(bc,bytes.len());
                            m.put(de,bytes);
                            c.state.reg.set24(Reg16::BC,(bc-usize::from(mode==Mode::ShortRead)) as u32);0
                        }
                        0x98=>{
                            let src=resolve(m.string(hl));let dst=resolve(m.string(de));
                            assert!(!self.card.contains_key(&dst));
                            let data=self.card.remove(&src).unwrap();self.card.insert(dst,data);0
                        }
                        _=>panic!("unexpected MOS call {a:02x}")
                    };
                    c.state.reg.set_a(status);
                }
            }
            c.state.set_pc(pc+2);
        }
        panic!("MOSlet did not return")
    }
}
fn main() {
    let args:Vec<_>=env::args().collect();
    let fresh=||Rig::new(Path::new(&args[1]),Path::new(&args[2]));
    for (mode, valid) in [(Mode::Save,true),(Mode::CrashBeforeSave,false),(Mode::CrashAfterSave,true),
                          (Mode::NoReport,false),(Mode::Partial,false),(Mode::BadFlags,false),
                          (Mode::BadTicks,false),(Mode::WrongOffset,false)] {
        let mut r=fresh();
        for i in 0..6 {
            let msg=r.boot(if i==1 {mode} else {Mode::Save});
            assert_eq!(r.runs.len(),i+1,"{msg}");
            assert_eq!(r.runs[i], format!("/NURPTEST/{}",IDS[i]));
            if i<5 {
                let extra=r.invoke(Mode::Save);
                assert_eq!(r.runs.len(),i+1);
                assert!(extra.contains("Reset Console8"));
            } else {assert!(msg.contains(if valid {"6/6 reports saved"} else {"5/6 reports saved"}),"{msg}")}
        }
        assert!(r.card.contains_key(DONE));assert!(!r.card.contains_key(ARMED));
        assert!(r.boot(Mode::Save).is_empty());assert_eq!(r.runs.len(),6);
    }
    let mut r=fresh();
    r.card.insert("/NURPTEST/U1024/DEADLINE.BIN".into(),vec![9]);
    assert!(r.boot(Mode::Save).contains("stopped:"));assert!(r.runs.is_empty());
    assert_eq!(r.card["/NURPTEST/U1024/DEADLINE.BIN"],[9]);
    let mut r=fresh();
    assert!(r.boot(Mode::ShortRead).contains("stopped:"));assert!(r.runs.is_empty());
    assert!(!r.card.contains_key("/NURPTEST/U1024/ATTEMPT.TAG"));
    let mut r=fresh();
    for _ in 0..5 {r.boot(Mode::Save);}
    r.boot(Mode::CrashAfterSave);
    assert!(r.boot(Mode::Save).contains("6/6 reports saved"));assert_eq!(r.runs.len(),6);
    println!("Linked MOSlet: six reset queue, duplicate entry, saved/crashed/interrupted, invalid reports, orphan and short read passed.");
    if args.len()>3 {
        for (bin,cohort) in [("NURPV.bin","VDPL014"),("NURPB.bin","STOCK")] {
            let base=format!("/NURPTEST/{cohort}");
            let new=||{
                let mut r=fresh();
                r.runner=fs::read(Path::new(&args[3]).join(bin)).unwrap();
                r.card.remove(ARMED);
                r.card.insert(format!("{base}/ARMED.TAG"), vec![]);
                r
            };
            let mut r=new();
            let out=r.invoke(Mode::Save);
            assert!(out.contains("6/6 returned"),"{out}");
            for (i,id) in IDS.iter().enumerate() {
                let arm=format!("{base}/{id}");
                assert_eq!(r.runs[i],arm);
                assert!(r.card.contains_key(&format!("{arm}/RETURN.TAG")));
                assert_eq!(r.card[&format!("{arm}/DEADLINE.BIN")],r.reports[&format!("/NURPTEST/{id}")]);
            }
            assert!(r.card.contains_key(&format!("{base}/DONE.TAG")));
            assert!(r.boot(Mode::Save).contains("stopped:"));assert_eq!(r.runs.len(),6);
            for failure in [Mode::Partial,Mode::WrongOffset,Mode::BadTicks,Mode::NoReport,Mode::CrashBeforeSave,Mode::CrashAfterSave] {
                let mut r=new();
                r.invoke(failure);
                assert!(r.card.contains_key(&format!("{base}/BUSY.TAG")));
                assert!(!r.card.contains_key(&format!("{base}/U1024/RETURN.TAG")));
                assert!(!r.card.contains_key(&format!("{base}/DONE.TAG")));
                assert!(r.boot(Mode::Save).contains("stopped:"));assert_eq!(r.runs.len(),1);
            }
        }
        println!("Matched one-boot launchers: six consecutive guest returns in each; invalid, interrupted and duplicate sequences refused.");
    }
}
