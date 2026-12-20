// Independent binary driver for the official InpaintSurface.cpp.
// Reads (int32 rows, int32 cols, row-major float32 xyz) repeatedly on Linux x86-64.
#include "vc/core/util/InpaintSurface.hpp"
#include <cstdint>
#include <iostream>
int main(){
    int32_t dims[2];
    while (std::cin.read(reinterpret_cast<char*>(dims),sizeof dims)){
        if(dims[0]<=0||dims[0]>512||dims[1]<=0||dims[1]>512) return 2;
        cv::Mat_<cv::Vec3f> p(dims[0],dims[1]);
        const auto bytes=p.total()*p.elemSize();
        if(!std::cin.read(reinterpret_cast<char*>(p.data),bytes))return 3;
        const int32_t count=vc::core::util::inpaintSurfaceHoles(p);
        std::cout.write(reinterpret_cast<const char*>(&count),sizeof count);
        std::cout.write(reinterpret_cast<const char*>(p.data),bytes);
        if(!std::cout)return 4;
    }
    return std::cin.eof()?0:1;
}
