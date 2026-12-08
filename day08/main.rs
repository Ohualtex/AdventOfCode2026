use std::env;
use std::fs;
use std::path::Path;

struct Params {
    seed: String,
    start: usize,
    length: usize,
}

fn parse_params(raw: &str) -> Params {
    let mut seed = String::new();
    let mut start = 0usize;
    let mut length = 0usize;

    for line in raw.lines() {
        let line = line.trim();
        if let Some(v) = line.strip_prefix("Seed:") {
            seed = v.trim().to_string();
        } else if let Some(v) = line.strip_prefix("Password start:") {
            start = v.trim().parse().expect("invalid Password start");
        } else if let Some(v) = line.strip_prefix("Password length:") {
            length = v.trim().parse().expect("invalid Password length");
        }
    }

    Params { seed, start, length }
}

fn part1(params: &Params) -> String {
    let target_len = params.start - 1 + params.length;
    let mut buf = params.seed.as_bytes().to_vec();
    let mut step = 1usize;

    while buf.len() < target_len {
        let from = step - 1;
        let to = (from + step).min(buf.len());
        buf.reserve(to - from);
        for i in (from..to).rev() {
            let b = buf[i];
            buf.push(b);
        }
        step += 1;
    }

    String::from_utf8(buf[params.start - 1..target_len].to_vec()).expect("valid utf8")
}

fn part2(_params: &Params) -> String {
    // Unlocked after solving Part 1.
    "0".to_string()
}

fn main() {
    let path = env::args().nth(1).unwrap_or_else(|| {
        if Path::new("in.txt").exists() {
            "in.txt".to_string()
        } else {
            "input.txt".to_string()
        }
    });

    let raw = fs::read_to_string(path).expect("failed to read input");
    let params = parse_params(&raw);
    println!("Part 1: {}", part1(&params));
    println!("Part 2: {}", part2(&params));
}
