#include "parallel_search.hpp"
#include <algorithm>
#include <atomic>
#include <chrono>
#include <exception>
#include <iterator>
#include <mutex>
#include <stdexcept>
#include <thread>
#include <tuple>
using Clock=std::chrono::steady_clock;
void sort_matches(std::vector<Match>& m){std::sort(m.begin(),m.end(),[](const Match& a,const Match& b){return std::tie(a.file_path,a.line_number,a.line_text)<std::tie(b.file_path,b.line_number,b.line_text);});}
SearchResult parallel_search(const std::vector<std::string>& files,const SearchOptions& o,std::size_t count,Schedule schedule,std::size_t fail_after){
    SearchResult out;
    if(count<1 || count>8 || !valid_query(o)){out.errors.push_back("Invalid thread count or query");return out;}
    std::atomic<std::size_t> next{0};std::atomic<bool> stop{false};std::mutex merge;
    std::vector<std::thread> threads;threads.reserve(count);
    std::vector<WorkerStats> stats(count);std::vector<std::exception_ptr> failures(count);
    auto worker=[&](std::size_t id) noexcept {
        auto begin=Clock::now();WorkerStats s;s.worker_id=id;SearchResult local;
        try{
            auto handle=[&](std::size_t i){++s.files_attempted;auto r=search_file(files[i],o);s.files_scanned+=r.files_scanned;s.bytes_read+=r.bytes_read;s.match_count+=r.matches.size();s.error_count+=r.errors.size();local.matches.insert(local.matches.end(),std::make_move_iterator(r.matches.begin()),std::make_move_iterator(r.matches.end()));local.errors.insert(local.errors.end(),std::make_move_iterator(r.errors.begin()),std::make_move_iterator(r.errors.end()));};
            if(schedule==Schedule::Static){for(std::size_t i=id;i<files.size() && !stop.load();i+=count)handle(i);}
            else{while(!stop.load()){auto i=next.fetch_add(1,std::memory_order_relaxed);if(i>=files.size())break;handle(i);}}
            {std::lock_guard<std::mutex> guard(merge);out.matches.insert(out.matches.end(),std::make_move_iterator(local.matches.begin()),std::make_move_iterator(local.matches.end()));out.errors.insert(out.errors.end(),std::make_move_iterator(local.errors.begin()),std::make_move_iterator(local.errors.end()));out.files_scanned+=s.files_scanned;out.bytes_read+=s.bytes_read;}
        }catch(...){failures[id]=std::current_exception();stop.store(true);}
        s.elapsed_ms=std::chrono::duration<double,std::milli>(Clock::now()-begin).count();stats[id]=s;
    };
    std::exception_ptr launch_error;
    try{for(std::size_t id=0;id<count;++id){if(id==fail_after)throw std::runtime_error("Injected thread launch failure");threads.emplace_back(worker,id);}}
    catch(...){launch_error=std::current_exception();stop.store(true);}
    for(auto& t:threads)if(t.joinable())t.join();
    auto report=[&](std::exception_ptr e,const std::string& prefix){if(!e)return;try{std::rethrow_exception(e);}catch(const std::exception& x){out.errors.push_back(prefix+x.what());}catch(...){out.errors.push_back(prefix+"unknown error");}};
    bool fatal=static_cast<bool>(launch_error);report(launch_error,"Thread launch: ");
    for(std::size_t i=0;i<threads.size();++i){if(failures[i])fatal=true;report(failures[i],"Worker "+std::to_string(i)+": ");}
    if(fatal){out.matches.clear();out.files_scanned=0;out.bytes_read=0;out.workers.clear();}else{stats.resize(threads.size());out.workers=std::move(stats);}
    return out;
}
