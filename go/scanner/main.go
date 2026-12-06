package main

import (
	"encoding/json"
	"flag"
	"fmt"
	"net"
	"os"
	"sync"
	"time"
)

type PortResult struct {
	Host    string `json:"host"`
	Port    int    `json:"port"`
	Open    bool   `json:"open"`
	Service string `json:"service,omitempty"`
}

func scanPort(host string, port int, timeout time.Duration, out chan<- PortResult, wg *sync.WaitGroup) {
	defer wg.Done()
	addr := fmt.Sprintf("%s:%d", host, port)
	conn, err := net.DialTimeout("tcp", addr, timeout)
	if err != nil {
		out <- PortResult{Host: host, Port: port, Open: false}
		return
	}
	conn.Close()
	out <- PortResult{Host: host, Port: port, Open: true, Service: guessService(port)}
}

func guessService(port int) string {
	known := map[int]string{
		22: "ssh", 80: "http", 443: "https", 445: "smb",
		3306: "mysql", 3389: "rdp", 5432: "postgres", 6379: "redis",
	}
	return known[port]
}

func main() {
	host := flag.String("host", "", "target host or IP")
	start := flag.Int("start", 1, "start port")
	end := flag.Int("end", 1024, "end port")
	timeoutMs := flag.Int("timeout", 800, "dial timeout ms")
	format := flag.String("format", "json", "output format: json|text")
	flag.Parse()

	if *host == "" {
		fmt.Fprintln(os.Stderr, "error: -host required")
		os.Exit(2)
	}

	timeout := time.Duration(*timeoutMs) * time.Millisecond
	results := make(chan PortResult, *end-*start+1)
	var wg sync.WaitGroup

	sem := make(chan struct{}, 200)
	for p := *start; p <= *end; p++ {
		wg.Add(1)
		sem <- struct{}{}
		go func(p int) {
			defer func() { <-sem }()
			scanPort(*host, p, timeout, results, &wg)
		}(p)
	}

	go func() { wg.Wait(); close(results) }()

	open := []PortResult{}
	for r := range results {
		if r.Open {
			open = append(open, r)
		}
	}

	if *format == "json" {
		json.NewEncoder(os.Stdout).Encode(map[string]any{"host": *host, "open": open})
	} else {
		for _, r := range open {
			fmt.Printf("%s:%d open %s\n", r.Host, r.Port, r.Service)
		}
	}
}
