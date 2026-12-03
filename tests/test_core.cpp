#include "parallel_search.hpp"
#include "file_scanner.hpp"
#include <filesystem>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <tuple>
#include <chrono>
namespace fs=std::filesystem;
void check(bool cond,const char* msg){if(!cond)throw std::runtime_error(msg);}
int main(){
    auto root=fs::temp_directory_path()/("fsm-test-"+std::to_string(std::chrono::steady_clock::now().time_since_epoch().count()));fs::create_directories(root/"sub");
    struct Cleanup{fs::path p;~Cleanup(){std::error_code ec;fs::remove_all(p,ec);}} cleanup{root};
    try{
        {std::ofstream f(root/"a.txt",std::ios::binary);f<<"memory thread\r\nMEMORY\nmemory memory\nvirtual memory\nnetwork";}
        {std::ofstream f(root/"empty.txt");}{std::ofstream f(root/"sub"/"b.txt");f<<"memory\n";}{std::ofstream f(root/"ignore.log");f<<"memory";}
        SearchOptions o{"memory",SearchOperator::Contains,"",false,false};auto p=(root/"a.txt").string();
        auto r=search_file(p,o);check(r.files_scanned==1&&r.matches.size()==3,"case sensitive / duplicate line");check(r.matches[0].line_text=="memory thread","CRLF");
        o.ignore_case=true;check(search_file(p,o).matches.size()==4,"ignore case");o.ignore_case=false;
        o.op=SearchOperator::And;o.second_query="thread";check(search_file(p,o).matches.size()==1,"AND");o.op=SearchOperator::Or;o.second_query="network";check(search_file(p,o).matches.size()==4,"OR no final newline");o.op=SearchOperator::Not;o.second_query="virtual";check(search_file(p,o).matches.size()==2,"NOT");
        o.op=SearchOperator::Contains;o.whole_word=true;check(!matches_line("memoryx",o)&&matches_line("(memory)",o),"whole word");o.whole_word=false;
        check(search_file((root/"empty.txt").string(),o).files_scanned==1,"empty success");check(!search_file((root/"missing.txt").string(),o).errors.empty(),"missing file");
        ScanOptions scan;check(list_files(root.string(),scan).files.size()==2,"nonrecursive");scan.recursive=true;auto files=list_files(root.string(),scan).files;check(files.size()==3,"recursive");
        auto ref=parallel_search(files,o,1);sort_matches(ref.matches);check(ref.matches.size()==4,"reference matches");
        for(auto s:{Schedule::Static,Schedule::Dynamic})for(std::size_t n:{1,2,4,8}){
            auto x=parallel_search(files,o,n,s);sort_matches(x.matches);check(x.errors.empty()&&x.files_scanned==3&&x.matches.size()==ref.matches.size(),"parallel counts");
            for(std::size_t i=0;i<x.matches.size();++i)check(std::tie(x.matches[i].file_path,x.matches[i].line_number,x.matches[i].line_text)==std::tie(ref.matches[i].file_path,ref.matches[i].line_number,ref.matches[i].line_text),"exact parallel equality");
            std::size_t attempted=0,scanned=0,matched=0;std::uintmax_t bytes=0;for(auto& w:x.workers){attempted+=w.files_attempted;scanned+=w.files_scanned;matched+=w.match_count;bytes+=w.bytes_read;}check(attempted==3&&scanned==3&&matched==4&&bytes==x.bytes_read&&x.workers.size()==n,"worker totals");
        }
        for(auto s:{Schedule::Static,Schedule::Dynamic})for(std::size_t fail:{0,1,3}){auto x=parallel_search(files,o,4,s,fail);check(!x.errors.empty()&&x.files_scanned==0&&x.matches.empty()&&x.workers.empty(),"injected launch failure joins all workers and discards partial output");}
        check(!parallel_search(files,o,0).errors.empty(),"invalid threads");check(!parallel_search(files,o,9).errors.empty(),"too many threads");
        auto missing=parallel_search({p,(root/"missing.txt").string()},o,2,Schedule::Dynamic);check(missing.files_scanned==1&&missing.errors.size()==1,"partial read errors");
        auto empty=parallel_search({},o,8,Schedule::Dynamic);check(empty.matches.empty()&&empty.errors.empty()&&empty.workers.size()==8,"empty work queue");
        std::cout<<"PASS: search, scanner, exact scheduling equality, worker totals, launch failure, invalid and empty inputs\n";
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}return 0;
}
