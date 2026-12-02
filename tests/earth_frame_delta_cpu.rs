// Drive the linked publication code and compare its complete wire bytes with
// an independent oracle. No GPU, simulated gameplay timing or frame score.
use super::{Machine, Path, Reg16, Test};

pub fn check(dir: &Path, arm: &str) {
    let batch = arm == "sync" || arm == "async";
    let mut t = Test::load(dir);
    let rec = t.s["air_base"];
    t.c.state.reg.set24(Reg16::IY, rec);
    let mut frames = [None; 32];
    // Force boundary writes and full->short->mixed recoding of the same storage.
    for tick in 0..5u8 {
        t.call("trace_begin_frame");
        t.packets.clear();
        let mut wire = Vec::new();
        let mut omitted = 0;
        for i in 0..32u8 {
            let id = 12 + i;
            let frame = if i == 0 { 255 } else { (i + u8::from(tick >= 2 && i%2==1))%6 };
            let x = i16::from(i)*37 - 513;
            let y = i16::from(tick)*181 - 210;
            t.m.poke(rec, id);
            t.m.poke(rec+t.s["sprite_frame"], frame);
            t.m._poke24(rec+t.s["sprite_x"], ((i32::from(x)*256+153) as u32)&0xffffff);
            t.m._poke24(rec+t.s["sprite_y"], ((i32::from(y)*256+19) as u32)&0xffffff);
            wire.extend([23,27,4,id]);
            if frames[i as usize] != Some(frame) {
                wire.extend([23,27,10,frame]);
                frames[i as usize] = Some(frame);
            } else { omitted += 1; }
            wire.extend([23,27,13]); wire.extend((x+128).to_le_bytes()); wire.extend((y+48).to_le_bytes());
            t.call("pose_publish");
        }
        t.call("pose_barrier");
        assert_eq!(t.packets.concat(), wire, "{arm} update {tick}");
        assert_eq!(t.packets.len(), if batch {1} else {96-omitted});
        assert_eq!(usize::from(t.m.peek(t.s["pose_frame_sends"])), t.packets.len());
        assert_eq!(usize::from(t.m.peek(t.s["df_omitted"])), omitted);
        let row = t.m._peek24(t.s["trace_cursor"]);
        t.m.poke(t.s["dl_flags"],1);
        t.c.state.reg.set24(Reg16::HL,2);
        t.call("trace_append");
        assert_eq!(t.m._peek24(t.s["trace_cursor"]),row+10);
        assert_eq!(usize::from(t.m.peek(row+5)),t.packets.len());
        assert_eq!(usize::from(t.m.peek(row+9)),(omitted<<2)|1);
        // The last select in a batch must be visible to legacy frame writers.
        assert_eq!(t.m.peek(t.s["df_selected"]), 43);
        if tick == 2 {
            t.call("vdu_sprite_next_frame"); frames[31]=None;
        }
        if tick == 3 {
            t.call("vdu_sprite_reset"); frames=[None;32];
        }
    }
    // Allocate an actual previously-used slot. Frame zero/255 is not an
    // invalid sentinel. Verify the normal second-pass frame/move/show sequence.
    t.call("table_init");
    t.c.state.reg.set24(Reg16::IX,rec);
    t.c.state.reg.set24(Reg16::BC,32<<8);
    t.call("table_get_next_id");
    assert_eq!(t.m.peek(t.s["df_cache"]+2*12),0);
    t.c.state.reg.set24(Reg16::IY,rec);
    t.m.poke(rec+t.s["sprite_frame"],255);
    t.m.poke(rec+t.s["sprite_type"],0x81);
    t.m.poke(rec+t.s["sprite_collisions"],1<<t.s["sprite_alive"]);
    t.c.state.reg.set24(Reg16::BC,1<<8);
    t.packets.clear();
    t.call("move_sprite_group");
    assert_eq!(t.packets.iter().map(|p|p[2]).collect::<Vec<_>>(),[4,10,13,11]);
    assert_eq!(&t.packets[1],[23,27,10,255].as_slice());
    // External absolute write, ordinary shared path, clear list, and repeated
    // forced show. None may leave a stale entry or skip a required select.
    t.c.state.reg.set16(Reg16::AF,5<<8);
    t.call("vdu_sprite_select_frame");
    t.c.state.reg.set24(Reg16::IY,rec);
    t.packets.clear();
    t.call("df_publish_ordinary"); t.call("df_publish_ordinary");
    assert_eq!(t.packets,[vec![23,27,10,255]]);
    t.call("vdu_sprite_clear_frames");
    t.call("df_publish_ordinary");
    assert_eq!(t.packets.last().unwrap(), &[23,27,10,255]);
    t.m.poke(rec+t.s["sprite_type"],0x81);
    t.c.state.reg.set24(Reg16::BC,1<<8);
    t.packets.clear(); t.call("move_sprite_group");
    assert_eq!(t.packets.iter().map(|p|p[2]).collect::<Vec<_>>(),[4,10,13,11]);
    println!("{arm}: full/mixed/unchanged batches, allocation, show and frame-writer checks passed");
}
