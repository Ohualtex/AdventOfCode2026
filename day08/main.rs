use std::env;
use std::fs;
use std::path::Path;

const PART2_OFFSET: u128 = 100_000_000_000_000;

struct Params {
    seed: String,
    start: u128,
    length: usize,
}

fn parse_params(raw: &str) -> Params {
    let mut seed = String::new();
    let mut start = 0u128;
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

fn char_at(seed: &[u8], mut idx: u128) -> u8 {
    let l0 = seed.len() as u128;
    while idx >= l0 {
        let d = idx - l0;
        let mut n = ((1 + 8 * d).isqrt() + 1) / 2;
        while n * (n - 1) / 2 > d {
            n -= 1;
        }
        while n * (n + 1) / 2 <= d {
            n += 1;
        }
        let prev_len = l0 + n * (n - 1) / 2;
        let off = idx - prev_len;
        idx = (2 * n - 2) - off;
    }
    seed[idx as usize]
}

fn password_at(seed: &[u8], start_1based: u128, length: usize) -> String {
    let bytes: Vec<u8> = (0..length as u128)
        .map(|i| char_at(seed, start_1based - 1 + i))
        .collect();
    String::from_utf8(bytes).expect("valid utf8")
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
    let seed = params.seed.as_bytes();

    println!("Part 1: {}", password_at(seed, params.start, params.length));
    println!(
        "Part 2: {}",
        password_at(seed, params.start + PART2_OFFSET, params.length)
    );
}
