// Execute the ACTUAL classic sketch callbacks/worker with mocked peripherals.
#define CALCVISION_NATIVE_TEST 1
#include <cassert>
#include <iostream>
#include "../../firmware/esp32cam_calcvision/esp32cam_calcvision.ino"
static bool modelOK=true; static int requests=0;
static std::string modelText;
static std::string modelError="ERROR NETWORK TIMEOUT";
LlmResult askVisionLlm(const uint8_t*jpeg,size_t len,int,const char*,const char*) {
 assert(jpeg==fakeJpeg && len==sizeof(fakeJpeg)); ++requests;
 return {modelOK,modelOK?modelText:modelError,10};
}
void command(std::initializer_list<long long> list){
 TIVar::intToSizeWord(list.size(),data);int off=2;
 for(auto v:list)off+=TIVar::longToReal8x(v,data+off,TI84);
 assert(onGetAsCBL2(VarTypes82::VarRList,TI84,off)==0);
}
std::vector<long long> status(){
 int hl=0,dl=0; data_callback cb=nullptr;
 assert(onSendAsCBL2(VarTypes82::VarRList,TI84,&hl,&dl,&cb)==0);
 assert(dl==38 && TIVar::sizeWordToInt(data)==4);
 std::vector<long long> out;for(int i=0;i<4;i++)out.push_back(realToLL(data+2+i*9,TI84));return out;
}
int main(){
 setup();assert(cameraReady);assert(capturedConfig.pin_pwdn==32 && capturedConfig.pin_xclk==0);
 assert(capturedConfig.fb_count==1);assert(LINK_TIP_PIN==13 && LINK_RING_PIN==14);
 assert(status()[0]==R_IDLE);
 modelText="";for(int i=1;i<=30;i++)modelText+="STEP "+std::to_string(i)+": WORK OUT THE NEXT EQUATION CAREFULLY\n";
 modelText+="ANS: X=2\nY1=x^2-5x+6";
 command({1,22,8});assert(status()[0]==R_BUSY);
 int before=requests;command({1,22,8});assert(requests==before);solveOnce();
 assert(requests==before+1 && acquired==released);auto st=status();
 assert(st[0]==R_PAGE && st[2]>=3);
 int total=st[2];for(int page=1;page<=total;page++){
 command({2,page});st=status();assert(st[1]==page && st[2]==total);
 std::string expected;assert(st[3]==cv::encodePage(job.pages[page-1],22,false,expected));
 assert(pendingString==expected && expected.size()<=176);
 int hl=0,dl=0;data_callback cb=nullptr;
 assert(onSendAsCBL2(VarTypes82::VarString,TI84,&hl,&dl,&cb)==0);
 assert(TIVar::sizeWordToInt(data)==st[3]);assert(std::string((char*)data+2,dl-2)==expected);
 }
 command({2,9999});assert(status()[1]==total);
 command({4});assert(status()[0]==R_PLOT && !pendingString.empty());
 command({9});assert(status()[0]==R_IDLE);
 modelOK=false;command({1,22,8});solveOnce();assert(status()[0]==R_ERROR);
 assert(job.error=="ERROR NETWORK TIMEOUT" && acquired==released);
 modelError="ERROR JSON InvalidInput";command({1,22,8});solveOnce();assert(status()[0]==R_ERROR && job.error==modelError);
 modelError="ERROR EMPTY ANSWER";command({1,22,8});solveOnce();assert(status()[0]==R_ERROR && job.error==modelError);
 fakeClock=false;command({1,22,8});solveOnce();assert(status()[0]==R_ERROR && job.error=="ERROR CLOCK SYNC" && acquired==released);fakeClock=true;
 fakeCamera=false;command({1,22,8});solveOnce();assert(status()[0]==R_ERROR && job.error=="ERROR CAMERA");
 fakeCamera=true;fakeWifi=false;command({1,22,8});solveOnce();assert(status()[0]==R_ERROR && job.error=="ERROR NO WIFI" && acquired==released);
 fakeWifi=true;cameraReady=false;command({1,22,8});solveOnce();assert(job.error=="ERROR CAMERA INIT");
 fakePsram=false;assert(!cameraInit());
 assert(onGetAsCBL2(VarTypes82::VarRList,TI84,1)==-1);
 TIVar::intToSizeWord(100,data);assert(onGetAsCBL2(VarTypes82::VarRList,TI84,11)==-1);
 std::cout<<"PASS actual sketch: JPEG -> mock model -> real formatter -> real CBL callbacks; "<<total<<" pages; error/timeout/camera/WiFi/truncation paths\n";
}
