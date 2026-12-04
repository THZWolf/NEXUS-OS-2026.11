// Copyright Epic Games, Inc. All Rights Reserved.

#include "pch.h"
#include "DebugLog.h"
#include "AntiCheatNetworkTransport.h"

FAntiCheatNetworkTransport::FAntiCheatNetworkTransport(): TCPClient(4096)
{
	TCPClient.SetOnBufferReceivedCallback([this](char* Buffer, size_t Length) { Receive(Buffer, Length); });
}

FAntiCheatNetworkTransport::~FAntiCheatNetworkTransport()
{

}

bool FAntiCheatNetworkTransport::Connect(const char* Host, uint16_t Port)
{
	return TCPClient.Connect(Host, Port);
}

void FAntiCheatNetworkTransport::Disconnect()
{
	ReceiveBuffer.clear();
	TCPClient.Disconnect();
}

void FAntiCheatNetworkTransport::SetOnNewMessageCallback(FOnNewMessageCallback Callback)
{
	OnNewMessageCallback = std::move(Callback);
}

void FAntiCheatNetworkTransport::SetOnClientActionRequiredCallback(FOnClientActionRequiredCallback Callback)
{
	OnClientActionRequiredCallback = std::move(Callback);
}

void FAntiCheatNetworkTransport::Send(const EOS_AntiCheatClient_OnMessageToServerCallbackInfo* Message)
{
	constexpr uint32_t MaxMessageSize = 4096;
	char Buffer[MaxMessageSize] = {};
	size_t BufferPos = {};

	constexpr FMessageType MessageType = FMessageType::Opaque;
	const uint32_t MessageLength = Message->MessageDataSizeBytes;

	const uint32_t TotalMessageSize = sizeof(MessageType) + sizeof(MessageLength) + Message->MessageDataSizeBytes;
	if (TotalMessageSize <= MaxMessageSize)
	{
		Write(MessageType, Buffer, BufferPos);
		Write(MessageLength, Buffer, BufferPos);
		Write(Message->MessageData, Message->MessageDataSizeBytes, Buffer, BufferPos);

		TCPClient.Send(Buffer, BufferPos);
	}
	else
	{
		FDebugLog::LogError(L"Unexpected message size: %u.", TotalMessageSize);
	}
}

void FAntiCheatNetworkTransport::Send(const FRegistrationInfoMessage& Message)
{
	char Buffer[4096] = {};
	size_t BufferPos = {};

	constexpr FMessageType MessageType = FMessageType::RegistrationInfo;
	const uint32_t MessageLength = 
		static_cast<uint32_t>(Message.ProductUserId.size() + 1) +
		static_cast<uint32_t>(Message.EOSConnectIdTokenJWT.size() + 1) +
		sizeof(Message.ClientPlatform);

	Write(MessageType, Buffer, BufferPos);
	Write(MessageLength, Buffer, BufferPos);

	Write(Message.ProductUserId.c_str(), Message.ProductUserId.size() + 1, Buffer, BufferPos);
	Write(Message.EOSConnectIdTokenJWT.c_str(), Message.EOSConnectIdTokenJWT.size() + 1, Buffer, BufferPos);
	Write(Message.ClientPlatform, Buffer, BufferPos);

	TCPClient.Send(Buffer, BufferPos);
}

bool FAntiCheatNetworkTransport::ProcessMessage()
{
	if (ReceiveBuffer.size() < MessageHeaderSize)
	{
		return false;
	}

	size_t Position = 0;
	char* Buffer = ReceiveBuffer.data();

	const FMessageType MessageType = Read<FMessageType>(Buffer, Position);
	const uint32_t MessageLength = Read<uint32_t>(Buffer, Position);

	const size_t TotalMessageSize = MessageHeaderSize + MessageLength;
	if (ReceiveBuffer.size() < TotalMessageSize)
	{
		return false;
	}

	if (MessageType == FMessageType::Opaque)
	{
		const char* Message = Read<char*>(Buffer, MessageLength, Position);
		OnNewMessageCallback(Message, MessageLength);
	}
	else if (MessageType == FMessageType::ClientActionRequired)
	{
		EOS_AntiCheatCommon_OnClientActionRequiredCallbackInfo Message = {};
		Message.ClientAction = Read<EOS_EAntiCheatCommonClientAction>(Buffer, Position);
		Message.ActionReasonCode = Read<EOS_EAntiCheatCommonClientActionReason>(Buffer, Position);
		Message.ActionReasonDetailsString = Read<char*>(Buffer, strlen(Buffer + Position) + 1, Position);
		OnClientActionRequiredCallback(Message);
	}

	ReceiveBuffer.erase(ReceiveBuffer.begin(), ReceiveBuffer.begin() + TotalMessageSize);
	return true;
}

void FAntiCheatNetworkTransport::Receive(char* Buffer, size_t Length)
{
	ReceiveBuffer.insert(ReceiveBuffer.end(), Buffer, Buffer + Length);
	while (ProcessMessage())
	{
	}
}

void FAntiCheatNetworkTransport::Update()
{
	TCPClient.Update();
}
