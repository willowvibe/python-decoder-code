// The same report, rewritten in Rust (standard library only, one thread).
use std::collections::HashMap;
use std::fs::File;
use std::io::{BufRead, BufReader};

struct Stats {
    n: u64,
    errors: u64,
    total: u64,
    hist: Vec<u64>,
}

fn main() -> std::io::Result<()> {
    let path = std::env::args().nth(1).expect("usage: report <csv>");
    let mut reader = BufReader::new(File::open(path)?);
    let mut stats: HashMap<String, Stats> = HashMap::new();
    let mut line = String::new();
    reader.read_line(&mut line)?; // header
    loop {
        line.clear();
        if reader.read_line(&mut line)? == 0 {
            break;
        }
        let mut cols = line.trim_end().split(',').skip(1);
        let endpoint = cols.next().unwrap();
        let status: u16 = cols.next().unwrap().parse().unwrap();
        let ms: usize = cols.next().unwrap().parse().unwrap();
        if !stats.contains_key(endpoint) {
            let empty = Stats { n: 0, errors: 0, total: 0, hist: vec![0; 5001] };
            stats.insert(endpoint.to_string(), empty);
        }
        let s = stats.get_mut(endpoint).unwrap();
        s.n += 1;
        s.errors += (status >= 500) as u64;
        s.total += ms as u64;
        s.hist[ms.min(5000)] += 1;
    }
    let mut rows: Vec<_> = stats.iter().collect();
    rows.sort_by_key(|(endpoint, _)| endpoint.as_str());
    for (endpoint, s) in rows {
        let mut seen = 0;
        let p95 = s.hist.iter().position(|c| {
            seen += c;
            seen as f64 >= s.n as f64 * 0.95
        });
        println!("{},{},{},{:.2},{}", endpoint, s.n, s.errors, s.total as f64 / s.n as f64, p95.unwrap());
    }
    Ok(())
}
