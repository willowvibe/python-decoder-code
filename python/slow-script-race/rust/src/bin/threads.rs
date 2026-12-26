// The Rust report on every CPU core: each thread reads its own slice of the file (standard library only).
use std::collections::HashMap;
use std::fs::File;
use std::io::{BufRead, BufReader, Seek, SeekFrom};
use std::thread;

struct Stats {
    n: u64,
    errors: u64,
    total: u64,
    hist: Vec<u64>,
}

impl Stats {
    fn new() -> Self {
        Stats { n: 0, errors: 0, total: 0, hist: vec![0; 5001] }
    }
}

fn part(path: &str, start: u64, end: u64) -> std::io::Result<HashMap<String, Stats>> {
    let mut file = File::open(path)?;
    file.seek(SeekFrom::Start(start))?;
    let mut reader = BufReader::new(file);
    let mut stats: HashMap<String, Stats> = HashMap::new();
    let mut line = String::new();
    // the header, or the end of a line the previous slice reads
    let mut at = start + reader.read_line(&mut line)? as u64;
    while at <= end {
        line.clear();
        let read = reader.read_line(&mut line)?;
        if read == 0 {
            break;
        }
        at += read as u64;
        let mut cols = line.trim_end().split(',').skip(1);
        let endpoint = cols.next().unwrap();
        let status: u16 = cols.next().unwrap().parse().unwrap();
        let ms: usize = cols.next().unwrap().parse().unwrap();
        if !stats.contains_key(endpoint) {
            stats.insert(endpoint.to_string(), Stats::new());
        }
        let s = stats.get_mut(endpoint).unwrap();
        s.n += 1;
        s.errors += (status >= 500) as u64;
        s.total += ms as u64;
        s.hist[ms.min(5000)] += 1;
    }
    Ok(stats)
}

fn main() -> std::io::Result<()> {
    let path = std::env::args().nth(1).expect("usage: threads <csv>");
    let size = std::fs::metadata(&path)?.len();
    let workers = thread::available_parallelism()?.get() as u64;
    let parts: Vec<_> = thread::scope(|scope| {
        let jobs: Vec<_> = (0..workers)
            .map(|i| {
                let path = &path;
                scope.spawn(move || part(path, size * i / workers, size * (i + 1) / workers))
            })
            .collect();
        jobs.into_iter().map(|j| j.join().unwrap()).collect::<Result<_, _>>()
    })?;
    let mut all: HashMap<String, Stats> = HashMap::new();
    for stats in parts {
        for (endpoint, s) in stats {
            let t = all.entry(endpoint).or_insert_with(Stats::new);
            t.n += s.n;
            t.errors += s.errors;
            t.total += s.total;
            for (a, b) in t.hist.iter_mut().zip(&s.hist) {
                *a += b;
            }
        }
    }
    let mut rows: Vec<_> = all.iter().collect();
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
