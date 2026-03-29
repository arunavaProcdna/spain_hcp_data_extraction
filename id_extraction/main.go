package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"net/http"
	"net/url"
	"os"
	"sync"
)

type Response struct {
	AaData []map[string]interface{} `json:"aaData"`
}

type PageResult struct {
	Page  int
	Codes []string
}

func fetchPage(client *http.Client, endpoint string, prov string, page int, pagePerCount int, wg *sync.WaitGroup, ch chan<- PageResult) {
	defer wg.Done()

	limit := (page - 1) * pagePerCount

	data := url.Values{
		"sEcho":                {"4"},
		"iColumns":             {"5"},
		"sColumns":             {",,,,"},
		"iDisplayStart":        {fmt.Sprintf("%d", limit)},
		"iDisplayLength":       {fmt.Sprintf("%d", pagePerCount)},
		"mDataProp_0":          {""},
		"sSearch_0":            {""},
		"bRegex_0":             {"false"},
		"bSearchable_0":        {"true"},
		"bSortable_0":          {"false"},
		"mDataProp_1":          {"nombreProfesional"},
		"sSearch_1":            {""},
		"bRegex_1":             {"false"},
		"bSearchable_1":        {"true"},
		"bSortable_1":          {"true"},
		"mDataProp_2":          {"apellido1Profesional"},
		"sSearch_2":            {""},
		"bRegex_2":             {"false"},
		"bSearchable_2":        {"true"},
		"bSortable_2":          {"true"},
		"mDataProp_3":          {"apellido2Profesional"},
		"sSearch_3":            {""},
		"bRegex_3":             {"false"},
		"bSearchable_3":        {"true"},
		"bSortable_3":          {"true"},
		"mDataProp_4":          {"codProfesional"},
		"sSearch_4":            {""},
		"bRegex_4":             {"false"},
		"bSearchable_4":        {"true"},
		"bSortable_4":          {"false"},
		"sSearch":              {""},
		"bRegex":               {"false"},
		"iSortCol_0":           {"2"},
		"sSortDir_0":           {"asc"},
		"iSortingCols":         {"1"},
		"origen":               {"1"},
		"provincia":            {prov},
		"centro":               {""},
		"nombre":               {""},
		"apellido":             {""},
		"apellido2Profesional": {""},
	}

	req, err := http.NewRequest("POST", endpoint, bytes.NewBufferString(data.Encode()))
	if err != nil {
		fmt.Println("Request error:", err)
		return
	}

	req.Header.Set("Content-Type", "application/x-www-form-urlencoded")
	req.Header.Set("User-Agent", "Mozilla/5.0")

	resp, err := client.Do(req)
	if err != nil {
		fmt.Println("HTTP error:", err)
		return
	}
	defer resp.Body.Close()

	body, err := io.ReadAll(resp.Body)
	if err != nil {
		fmt.Println("Read error:", err)
		return
	}

	var parsed Response
	err = json.Unmarshal(body, &parsed)
	if err != nil {
		fmt.Println("JSON parse error:", err)
		return
	}

var codes []string

for _, item := range parsed.AaData {
	switch v := item["codProfesional"].(type) {
	case string:
		codes = append(codes, v)
	case float64:
		codes = append(codes, fmt.Sprintf("%.0f", v)) // convert number → string
	}
}
	
	ch <- PageResult{Page: page, Codes: codes}
}

func appendToFile(filename string, data interface{}) {
	// Check if file exists
	_, err := os.Stat(filename)
	fileExists := err == nil

	var f *os.File

	if !fileExists {
		// Create new file and start JSON array
		f, err = os.OpenFile(filename, os.O_CREATE|os.O_WRONLY, 0644)
		if err != nil {
			fmt.Println("File error:", err)
			return
		}
		f.WriteString("[\n")
	} else {
		// Open existing file for read/write
		f, err = os.OpenFile(filename, os.O_RDWR, 0644)
		if err != nil {
			fmt.Println("File error:", err)
			return
		}

		
		stat, _ := f.Stat()
		size := stat.Size()

		if size > 2 {
			f.Truncate(size - 2) // remove "\n]"
			f.Seek(0, os.SEEK_END)
			f.WriteString(",\n")
		}
	}

	defer f.Close()

	// Write new JSON object
	enc := json.NewEncoder(f)
	enc.SetIndent("", "  ")
	enc.Encode(data)

	// Close JSON array
	f.WriteString("]\n")
}


func main() {
	endpoint := "https://reps.sanidad.gob.es/reps-web/repsProfesionalesController/listProfesionalesServiceJson.json"

	provisions := []string{"05"}
	client := &http.Client{}

	pagePerCount := 5
	batchSize := 20

	for _, prov := range provisions {
		fmt.Printf("Processing provision: %s\n", prov)

		page := 1

		for {
			var wg sync.WaitGroup
			ch := make(chan PageResult, batchSize)

			// spawn 4 goroutines (4 pages)
			for i := 0; i < batchSize; i++ {
				wg.Add(1)
				go fetchPage(client, endpoint, prov, page+i, pagePerCount, &wg, ch)
			}

			wg.Wait()
			close(ch)

			var batchCodes []string
			emptyPages := 0

			for res := range ch {
				fmt.Printf("Page %d fetched, records: %d\n", res.Page, len(res.Codes))

				if len(res.Codes) == 0 {
					emptyPages++
				}

				batchCodes = append(batchCodes, res.Codes...)
			}

			// append batch to file
			appendToFile("only5_author_id.json", map[string]interface{}{
				"prov":  prov,
				"count": len(batchCodes),
				"pages": fmt.Sprintf("%d-%d", page, page+batchSize-1),
				
				"codes": batchCodes,
			})

			// stop if all pages empty
			if emptyPages == batchSize {
				break
			}

			page += batchSize
		}
	}
}