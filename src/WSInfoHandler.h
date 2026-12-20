#ifndef WSINFOHANDLER_H_
#define WSINFOHANDLER_H_

#include <WSHandler.h>
// #include <BlankTimeMonitor.h>

class WSInfoHandler : public WSHandler {
public:
	typedef void (*CbFunc)();

	WSInfoHandler(CbFunc cbFunc) : cbFunc(cbFunc)
        // , pBlankingMonitor(NULL)
    {
	}

	virtual void handle(AsyncWebSocketClient *client, char *data);

    void setFSFree(const String& free) {
        fsFree = free;
    }
    void setFSSize(const String& size) {
        fsSize = size;
    }
    
	void setSsid(const String& ssid) {
		this->ssid = ssid;
	}

	void setMqttId(const String& mqttId) {
		this->mqttId = mqttId;
	}

	void setHostname(const String& hostname) {
		this->hostname = hostname;
	}

	void setRevision(const String& revision) {
		this->revision = revision;
	}

private:
	CbFunc cbFunc;

	// BlankTimeMonitor *pBlankingMonitor;
	String ssid;
    String fsSize;
    String fsFree;
	String mqttId;
	String hostname;
	String revision;
};


#endif /* WSINFOHANDLER_H_ */
